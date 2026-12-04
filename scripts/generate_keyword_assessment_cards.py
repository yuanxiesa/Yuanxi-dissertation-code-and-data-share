"""Generate printable Chapter 7 cards from the Zenodo sentence-level citation contexts."""

import argparse
from collections import defaultdict
from html import escape
from pathlib import Path
import re
import subprocess
import tempfile

from generate_assessment_cards import ROOT, escape as tex_escape, read_rows


def keyword_pattern(terms, *, plural_phrases=()):
    phrases = [re.escape(term).replace(r"\ ", r"\s+") for term in terms.split("; ")]
    phrases.extend(re.escape(phrase).replace(r"\ ", r"\s+") + "s"
                   for phrase in plural_phrases)
    phrases.sort(key=len, reverse=True)
    return re.compile(r"(?<!\w)(?:" + "|".join(phrases) + r")(?!\w)", re.IGNORECASE)


PROTOCOL_TERMS = (
    "quantum chemistry calculation; quantum chemical calculation; "
    "NMR chemical shift calculation; NMR chemical shift; NMR calculation; NMR shift prediction"
)
BOLTZMANN = keyword_pattern("Boltzmann")
PROTOCOL = keyword_pattern(PROTOCOL_TERMS)
ELEVATING = keyword_pattern(
    f"Boltzmann; {PROTOCOL_TERMS}; Python script; Script D",
    plural_phrases=("Python script",),
)
REDUCING = keyword_pattern(
    "density functional theory; DFT; geometry optimization; structural optimization; "
    "free energy calculation; MAE; CMAE; R²; R^2; R2; statistical error parameter; "
    "conformational search; conformational space generation; conformational analysis; "
    "conformational sampling; PCM; solvation model; scaling; slope; intercept; "
    "basis set; GIAO"
)


def escape_context_tex(text):
    return tex_escape(text.replace("\N{HYPHEN}", "-")).replace("∼", r"\ensuremath{\sim}")


def assess_context(text, number, *, tex=False):
    escape_text = escape_context_tex if tex else escape
    matches = sorted(
        [(match.start(), match.end(), kind)
         for pattern, kind in ((ELEVATING, "elevating"), (REDUCING, "reducing"))
         for match in pattern.finditer(text)]
    )
    highlighted = []
    position = 0
    for start, end, kind in matches:
        highlighted.extend((
            escape_text(text[position:start]),
            (rf"{{\color{{{kind}}}\bfseries {escape_text(text[start:end])}}}" if tex
             else f'<mark class="{kind}">{escape_text(text[start:end])}</mark>'),
        ))
        position = end
    highlighted.append(escape_text(text[position:]))
    kinds = {kind for _, _, kind in matches}
    label = " and ".join(f"Risk-{kind.lower()}" for kind in sorted(kinds))
    if tex:
        block = (rf"\textbf{{Context {number}}}\par"
                 rf"{{\small {label or 'No keyword match'}}}\par" + "\n"
                 + "".join(highlighted) + r"\par\medskip")
        return kinds, block
    block = (
        f'<section><h2>Context {number}</h2>'
        f'<p class="evidence">{label or "No keyword match"}</p>'
        f'<blockquote>{"".join(highlighted)}</blockquote></section>'
    )
    return kinds, block


def synthesize(evidence):
    elevating = [str(i) for i, kinds in enumerate(evidence, 1) if "elevating" in kinds]
    if elevating:
        return "At high risk", (
            f"Risk-elevating keywords occur in the following contexts: {', '.join(elevating)}. "
            "One such match is sufficient for a high-risk verdict."
        )
    if evidence and all("reducing" in kinds for kinds in evidence):
        return "Not at risk", "Every citation context contains a risk-reducing keyword."
    if not evidence:
        return "At medium risk", "No citation context is available for keyword assessment."
    unmatched = [str(i) for i, kinds in enumerate(evidence, 1) if not kinds]
    return "At medium risk", (
        f"The following contexts contain no keyword match: {', '.join(unmatched)}. "
        "There is no risk-elevating match, and the evidence does not meet the rule for a not-at-risk verdict."
    )


def render_card(doi, label, contexts):
    assessed = [assess_context(text, i) for i, text in enumerate(contexts, 1)]
    verdict, synthesis = synthesize([kinds for kinds, _ in assessed])
    blocks = "\n".join(block for _, block in assessed)
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Keyword assessment · {escape(label)}</title>
<style>
body {{ background: #edf1f4; color: #243746; font: 17px/1.55 Georgia, serif; margin: 0; }}
main {{ background: white; border: 1px solid #aebdc6; margin: 2rem auto;
       max-width: 46rem; padding: clamp(1rem, 4vw, 2.5rem); }}
h1, h2, .evidence {{ font-family: system-ui, sans-serif; }}
h1 {{ margin: 0; font-size: 1.65rem; }}
h2 {{ margin: 0; font-size: 1rem; }}
p {{ margin: .4rem 0; }}
header, section {{ border-bottom: 1px solid #ccd6dd; padding: 1rem 0; }}
blockquote {{ margin: .6rem 0 0; white-space: pre-wrap; overflow-wrap: anywhere; }}
mark.elevating {{ background: #f7d6cb; color: #68271a; }}
mark.reducing {{ background: #dceee2; color: #164a38; }}
.evidence {{ font-size: .85rem; }}
@media print {{
  body {{ background: white; print-color-adjust: exact; -webkit-print-color-adjust: exact; }}
  main {{ padding: 0; border: 0; margin: 0; max-width: none; }}
  h2, .evidence {{ break-after: avoid; }}
}}
</style>
<main>
<header>
<h1>Keyword assessment card</h1>
<p>{escape(label)} · DOI {escape(doi)}</p>
</header>
<section aria-label="Publication verdict">
<h2>{escape(verdict)}</h2>
<p><strong>Synthesis.</strong> {escape(synthesis)}</p>
</section>
{blocks}
</main>
</html>
"""


def reasoning_tex(contexts):
    """Select schema figures from lexical cues and label their evidential scope."""
    figure_dir = ROOT / "output/defeasible-reasoning-v3"
    panels = []
    for pattern, title, filename in (
        (BOLTZMANN, "Boltzmann-weighted averaging", "boltzmann.png"),
        (PROTOCOL, "Protocol-level citation", "protocol-level-citation.png"),
        (REDUCING, "Citation scoped to other steps", "scoped-to-other-steps.png"),
    ):
        numbers = [str(i) for i, text in enumerate(contexts, 1) if pattern.search(text)]
        if numbers:
            figure = figure_dir / filename
            panels.append(
                rf"\textbf{{{title}}}\par "
                rf"{{\small Keyword cue in context(s) {', '.join(numbers)}.}}\par "
                rf"\includegraphics[width=\linewidth]{{\detokenize{{{figure}}}}}\par"
            )

    if not panels:
        return r"""\colorbox{wash}{\begin{minipage}{\dimexpr\linewidth-2\fboxsep\relax}
\centering\small
Default defeasible inference\par\smallskip
$\mathrm{Cite}(y,x)\overset{r_{1}}{\Rightarrow}\mathrm{UP}(x,y)$
\end{minipage}}\par"""
    return (
        r"{\small The diagrams show where each cue would bear on the schema if the indicated citation scope is confirmed.}\par\medskip "
        + "\n\\medskip\n".join(panels)
    )


def render_png(doi, label, contexts, output, *, reviewed_synthesis=None):
    assessed = [assess_context(text, i, tex=True) for i, text in enumerate(contexts, 1)]
    evidence = [kinds for kinds, _ in assessed]
    verdict, synthesis = synthesize(evidence)
    blocks = "\n".join(block for _, block in assessed)
    review = ""
    if reviewed_synthesis:
        review = r"\par\textbf{Reviewed accrual.} " + tex_escape(reviewed_synthesis)
    source = r"""\documentclass[11pt,border=5pt]{standalone}
\usepackage{amsmath,fontspec,graphicx,xcolor,ragged2e}
\setmainfont{Times New Roman}
\definecolor{ink}{HTML}{243746}
\definecolor{wash}{HTML}{F0F4F6}
\definecolor{elevating}{HTML}{932E19}
\definecolor{reducing}{HTML}{17634F}
\setlength{\fboxsep}{14pt}
\begin{document}
\fcolorbox{ink}{white}{\begin{minipage}{8.4in}
\color{ink}\RaggedRight
\setlength{\parskip}{5pt}
{\Large\bfseries Keyword Assessment Card}\par
""" + tex_escape(label) + r"""\par
{\small DOI: """ + tex_escape(doi) + r"""}\par
\medskip\hrule\medskip
{\large\bfseries """ + tex_escape(verdict) + r"""}\par
\textbf{Synthesis.} """ + tex_escape(synthesis) + review + r"""\par
\medskip\hrule\medskip
\begin{minipage}[t]{0.49\linewidth}\vspace{0pt}\RaggedRight
\textbf{Citation contexts}\par
""" + blocks + r"""
\end{minipage}\hfill
\begin{minipage}[t]{0.48\linewidth}\vspace{0pt}\RaggedRight
\textbf{Reasoning visualization}\par
""" + reasoning_tex(contexts) + r"""
\end{minipage}
\end{minipage}}
\end{document}
"""
    with tempfile.TemporaryDirectory(prefix="keyword-card-") as directory:
        work = Path(directory)
        (work / "card.tex").write_text(source, encoding="utf-8")
        result = subprocess.run(
            ["xelatex", "-interaction=nonstopmode", "-halt-on-error", "card.tex"],
            cwd=work, capture_output=True, text=True,
        )
        if result.returncode:
            raise RuntimeError(f"XeLaTeX failed for {doi}:\n{result.stdout[-4000:]}")
        subprocess.run(
            ["pdftoppm", "-png", "-singlefile", "-r", "300",
             str(work / "card.pdf"), str(output.resolve().with_suffix(""))],
            check=True,
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contexts", type=Path, nargs="?", default=ROOT / "data/data_all.csv")
    parser.add_argument("--context-column", default="Citation context (sent)")
    parser.add_argument("--doi-column", default="DOI")
    parser.add_argument("--base-results", type=Path, default=ROOT / "results/chpt6-results.csv")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "output/keyword-assessment-cards")
    parser.add_argument("--doi", action="append", help="Render only these DOIs. Repeat as needed.")
    parser.add_argument("--multi-context-only", action="store_true",
                        help="Render publications with at least two citation-context sentences")
    parser.add_argument("--format", choices=("png", "html"), default="html")
    args = parser.parse_args()

    if not args.contexts.is_file():
        parser.error(f"Missing {args.contexts}. Extract ML_input_data/data_all.csv from Zenodo record 14166498.")
    rows = read_rows(args.contexts)
    required = {args.doi_column, args.context_column}
    if not rows or not required <= rows[0].keys():
        parser.error("Context CSV must contain rows and columns " + ", ".join(sorted(required)))

    publications = {
        row["DOI"].strip().lower(): row["citation_label"]
        for row in read_rows(args.base_results) if row["verdict"] == "at risk"
    }
    selected = dict.fromkeys(d.strip().lower() for d in args.doi) if args.doi else publications
    missing = selected.keys() - publications.keys()
    if missing:
        parser.error("DOIs outside the Chapter 6 at-risk set: " + ", ".join(sorted(missing)))

    contexts = defaultdict(list)
    for row in rows:
        text = (row[args.context_column] or "").strip()
        doi = (row[args.doi_column] or "").strip().lower()
        if text and doi in selected:
            contexts[doi].append(text)
    if not contexts:
        parser.error("No citation contexts match the selected DOIs")

    if args.multi_context_only:
        selected = [doi for doi in selected if len(contexts[doi]) > 1]
        if not selected:
            parser.error("No selected publications have multiple citation contexts")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    for doi in selected:
        filename = re.sub(r"[^a-z0-9.-]+", "_", doi) + "." + args.format
        output = args.output_dir / filename
        if args.format == "png":
            render_png(doi, publications[doi], contexts[doi], output)
        else:
            output.write_text(render_card(doi, publications[doi], contexts[doi]), encoding="utf-8")
        print(output)


if __name__ == "__main__":
    main()
