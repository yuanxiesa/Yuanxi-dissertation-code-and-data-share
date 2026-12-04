"""Render Chapter 7 single-context cards with at most one keyword occurrence."""

import argparse
from collections import Counter, defaultdict
import csv
import html
from pathlib import Path
import re
import subprocess
import tempfile

from generate_assessment_cards import DEFAULT_METADATA, ROOT, assessment_card_tex, read_rows
from generate_keyword_assessment_cards import (
    BOLTZMANN, ELEVATING, PROTOCOL, REDUCING, assess_context, escape_context_tex,
)

DEFAULT_INFERENCE = r"""
\begin{center}
\begin{tikzpicture}[
  claim/.style={draw,rounded corners=3pt,inner sep=6pt,minimum height=22pt}
]
\node[claim] (cite) {$\mathrm{Cite}(y,x)$};
\node[claim,right=44pt of cite] (up) {$\mathrm{UP}(x,y)$};
\draw[-{Implies},double,double distance=1.3pt]
  (cite.east) -- node[above] {$r_1(y,x)$} (up.west);
\end{tikzpicture}
\end{center}
"""


def non_accrual_cases(context_path, results_path):
    labels = {
        row["DOI"].strip().lower(): row["citation_label"]
        for row in read_rows(results_path) if row["verdict"] == "at risk"
    }
    contexts = defaultdict(list)
    for row in read_rows(context_path):
        doi = row["DOI"].strip().lower()
        sentence = row["Citation context (sent)"].strip()
        if doi in labels and sentence:
            contexts[doi].append(sentence)

    for doi, sentences in sorted(contexts.items()):
        if len(sentences) != 1:
            continue
        sentence, = sentences
        elevating = ELEVATING.findall(sentence)
        reducing = REDUCING.findall(sentence)
        if len(elevating) + len(reducing) <= 1:
            yield doi, labels[doi], sentence, elevating, reducing


def assessment(sentence, elevating, reducing):
    if elevating:
        diagram = None
        if BOLTZMANN.search(sentence):
            diagram = "boltzmann.png"
        elif PROTOCOL.search(sentence):
            diagram = "protocol-level-citation.png"
        return "at high risk", elevating[0], "risk-elevating", diagram
    if reducing:
        return "not at risk", reducing[0], "risk-reducing", "scoped-to-other-steps.png"
    return "at medium risk", "", "", None


def justification_tex(sentence, term, category, verdict):
    _, context = assess_context(sentence, 1, tex=True)
    highlighted = context.split("\n", 1)[1]
    if term:
        color = category.removeprefix("risk-")
        explanation = (
            rf"The citation sentence contains the {category} keyword "
            rf"{{\color{{{color}}}\bfseries {escape_context_tex(term)}}}."
        )
    else:
        explanation = (
            "The citation sentence contains neither a risk-elevating nor a risk-reducing "
            "keyword. The default inference from citation to unreliability propagation "
            "remains defeasible."
        )
    explanation += f" Using the keyword rule, the publication is judged as ``{verdict}''."
    return (
        explanation + r"\par\vspace{10pt}\textbf{Citation context}\par"
        + "\n" + highlighted
    )


def visualization_tex(diagram, category, verdict):
    condition = f"Contains a {category} keyword" if category else "Contains no keyword match"
    rule = (
        r"\textbf{Keyword rule}\par "
        + escape_context_tex(condition)
        + r" $\rightarrow$ "
        + escape_context_tex(f"publication {verdict}")
        + r"\par\vspace{12pt}\textbf{Reasoning visualization}\par"
    )
    if diagram:
        path = ROOT / "dissertation/img/defeasible-reasoning-v3" / diagram
        return rule + rf"\includegraphics[width=\linewidth]{{\detokenize{{{path}}}}}\par"
    return rule + DEFAULT_INFERENCE


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contexts", type=Path, default=ROOT / "data/data_all.csv")
    parser.add_argument("--results", type=Path, default=ROOT / "results/chpt6-results.csv")
    parser.add_argument("--metadata", type=Path, default=DEFAULT_METADATA,
                        help="Publication metadata CSV with DOI and Title columns")
    parser.add_argument("--output-dir", type=Path,
                        default=ROOT / "output/non-accrual-assessment-cards")
    parser.add_argument("--doi", action="append", help="Render selected DOIs. Repeat as needed.")
    parser.add_argument("--count-only", action="store_true")
    args = parser.parse_args()

    cases = list(non_accrual_cases(args.contexts, args.results))
    if args.doi:
        selected = {doi.strip().lower() for doi in args.doi}
        missing = selected - {case[0] for case in cases}
        if missing:
            parser.error("DOIs outside the non-accrual group: " + ", ".join(sorted(missing)))
        cases = [case for case in cases if case[0] in selected]
    counts = Counter(assessment(sentence, elevating, reducing)[0]
                     for _, _, sentence, elevating, reducing in cases)
    print(f"{len(cases)} publications")
    for verdict, count in sorted(counts.items()):
        print(f"{count:3}  {verdict}")
    if args.count_only:
        return

    if not args.metadata.is_file():
        parser.error("Supply the publication title CSV with --metadata.")
    titles = {
        row["DOI"].strip().lower(): html.unescape(re.sub(r"<[^>]+>", "", row["Title"])).strip()
        for row in read_rows(args.metadata)
    }
    missing = [doi for doi, *_ in cases if not titles.get(doi)]
    if missing:
        parser.error("Missing publication titles for " + ", ".join(missing))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    manifest = []
    with tempfile.TemporaryDirectory(prefix="non-accrual-cards-") as directory:
        work = Path(directory)
        for number, (doi, label, sentence, elevating, reducing) in enumerate(cases, 1):
            verdict, term, category, diagram = assessment(sentence, elevating, reducing)
            citation = re.sub(r" \((\d{4}[a-z]?)\)$", r", \1", label)
            source = assessment_card_tex(
                citation.replace("\N{HYPHEN}", "-"), titles[doi], doi,
                justification_tex(sentence, term, category, verdict),
                visualization_tex(diagram, category, verdict), verdict,
                visualization_heading="", single_column=True,
            )
            source = source.replace(
                r"\usepackage[utf8]{inputenc}" + "\n" + r"\usepackage[T1]{fontenc}",
                "",
            ).replace(
                r"\usepackage{graphicx,amsmath,xcolor,newtxtext,newtxmath,ragged2e}",
                r"\usepackage{graphicx,amsmath,xcolor,fontspec,ragged2e,tikz}"
                + "\n" + r"\usetikzlibrary{arrows.meta,positioning}"
                + "\n" + r"\setmainfont{Times New Roman}"
                + "\n" + r"\definecolor{elevating}{HTML}{17634F}"
                + "\n" + r"\definecolor{reducing}{HTML}{B42121}",
            )
            (work / "card.tex").write_text(source, encoding="utf-8")
            result = subprocess.run(
                ["xelatex", "-interaction=nonstopmode", "-halt-on-error", "card.tex"],
                cwd=work, capture_output=True, text=True,
            )
            if result.returncode:
                raise RuntimeError(f"LaTeX failed for {doi}\n{result.stdout[-4000:]}")
            stem = f"{number:03d}_" + re.sub(r"[^a-z0-9.-]+", "_", doi)
            output = args.output_dir / stem
            subprocess.run(
                ["pdftoppm", "-png", "-singlefile", "-r", "300", str(work / "card.pdf"),
                 str(output)],
                check=True,
            )
            manifest.append({"DOI": doi, "citation": citation, "verdict": verdict,
                             "keyword": term, "png": output.name + ".png"})

    with (args.output_dir / "manifest.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["DOI", "citation", "verdict", "keyword", "png"])
        writer.writeheader()
        writer.writerows(manifest)


if __name__ == "__main__":
    main()
