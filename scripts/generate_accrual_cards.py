"""Render the initial Chapter 7 accrual review cards, with blank verdicts."""

import argparse
from collections import Counter, defaultdict
import csv
from html import unescape
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from generate_assessment_cards import DEFAULT_METADATA, ROOT, read_rows
from generate_keyword_assessment_cards import (
    BOLTZMANN, ELEVATING, PROTOCOL, REDUCING, assess_context, escape_context_tex,
    keyword_pattern,
)
from generate_non_accrual_cards import DEFAULT_INFERENCE

PYTHON_SCRIPT = keyword_pattern("Python script", plural_phrases=("Python script",))
SCRIPT_D = keyword_pattern("Script D")
FIGURES = ROOT / "output/defeasible-reasoning-v3"

SCOPE_NOTES = {
    "CC219": "The sentence describes use of a Python script to check for duplicate "
             "conformers and imaginary frequencies. Check whether reference 83 covers those checks.",
    "CC255": "The sentence reports adoption of Hoye’s protocol for structure assignment.",
    "CC256": "The authors report adapting Hoye’s protocol for the averaging. "
             "DFT describes how the shielding tensors and chemical shifts were computed.",
    "CC331": "The sentence groups references 21 and 22 after the MAE comparison. "
             "Check whether reference 21 also covers the averaging.",
    "CC332": "Reference 21 appears in a group of references for DNA and phylogenetic methods. "
             "Check which source supports each method.",
    "CC333": "Reference 21 appears in a group of references for prior uses of the RPB2 gene. "
             "Check its role in the comparison.",
    "CC334": "Reference 21 follows the determination of the MAE.",
    "CC365": "Reference 25 follows the Boltzmann averaging of shielding values. DFT describes "
             "those values. Reference 16 follows the description of scaling.",
    "CC366": "The script phrase establishes the mention premise. The authors cite reference 25 "
             "for modified scripts used to validate optimized geometries, which supplies "
             "the separate other-step premise.",
    "CC394": "Reference 51 follows a sentence describing scaling, referencing, and averaging. "
             "Check whether its scope includes the averaging.",
    "CC395": "Reference 51 follows the scaling factors. Boltzmann averaging appears later "
             "as a subsequent operation.",
    "CC396": "Reference 51 follows the scaling factors. Boltzmann averaging appears later "
             "as a subsequent operation.",
    "CC397": "The sentence attributes the intercept and slope to Willoughby et al., reference 51.",
}

SCHEMAS = (
    (BOLTZMANN, "Averaging-step citation", "boltzmann.png",
     "Check whether the cited protocol is the source for the averaging."),
    (PROTOCOL, "Protocol-level citation", "protocol-level-citation.png",
     "Check whether the citation supports adoption of the protocol as a whole."),
    (PYTHON_SCRIPT, "Python-script mention", "python-script.png",
     "The phrase establishes the mention premise. Check the stated task and implementation."),
    (REDUCING, "Other-step citation", "scoped-to-other-steps.png",
     "Check whether the cited protocol is scoped to the other step indicated by the cue."),
)


def accrual_cases(context_path, results_path):
    labels = {
        row["DOI"].strip().lower(): row["citation_label"]
        for row in read_rows(results_path) if row["verdict"] == "at risk"
    }
    contexts = defaultdict(list)
    for row in read_rows(context_path):
        doi = row["DOI"].strip().lower()
        sentence = row["Citation context (sent)"].strip()
        if doi in labels and sentence:
            contexts[doi].append((row["CC_ID"].strip(), sentence))
    missing = labels.keys() - contexts.keys()
    if missing:
        raise ValueError("Missing citation sentences for " + ", ".join(sorted(missing)))

    for doi, sentences in sorted(contexts.items()):
        matches = sum(len(pattern.findall(sentence)) for _, sentence in sentences
                      for pattern in (ELEVATING, REDUCING))
        if len(sentences) > 1 or matches > 1:
            yield doi, labels[doi], sentences


def context_tex(number, context_id, sentence):
    _, block = assess_context(sentence, number, tex=True)
    highlighted = block.split("\n", 1)[1]
    notes = []
    panels = []
    for pattern, heading, filename, note in SCHEMAS:
        if pattern.search(sentence) or (context_id == "CC366" and pattern is REDUCING):
            figure = FIGURES / filename
            panels.append(
                rf"\textbf{{{heading}}}\par "
                rf"\includegraphics[width=\linewidth]{{\detokenize{{{figure}}}}}\par"
            )
            notes.append(note)
    if SCRIPT_D.search(sentence):
        notes.append("Script D is named. Check whether the authors report using it for averaging.")
        panels.append(
            r"\textbf{Script D use}\par"
            r"\begin{center}$\mathrm{Use}(y,z)\overset{r_{2b}(y,z)}{\Rightarrow}"
            r"\mathrm{UP}(z,y)$\end{center}"
        )
    if not panels:
        notes.append("No keyword cue. Check what the citation attributes to the protocol.")
        panels.append(DEFAULT_INFERENCE)

    scope = SCOPE_NOTES.get(context_id, " ".join(notes))
    return (
        rf"\textbf{{Context {number} ({escape_context_tex(context_id)})}}\par "
        + highlighted + r"\textbf{Scope.} " + escape_context_tex(scope) + r"\par\medskip"
        + "\n".join(panels)
    )


def card_tex(doi, label, title, contexts):
    body = "\n\\par\\medskip{\\color{ink!30}\\hrule}\\medskip\n".join(
        context_tex(number, context_id, sentence)
        for number, (context_id, sentence) in enumerate(contexts, 1)
    )
    return r"""\documentclass[11pt]{article}
\usepackage{fontspec,graphicx,amsmath,xcolor,tikz}
\usetikzlibrary{arrows.meta,positioning}
\usepackage[active,tightpage]{preview}
\setmainfont{Times New Roman}
\setlength{\PreviewBorder}{4pt}
\definecolor{ink}{HTML}{243746}
\definecolor{elevating}{HTML}{17634F}
\definecolor{reducing}{HTML}{B42121}
\setlength{\parindent}{0pt}
\setlength{\fboxsep}{14pt}
\begin{document}\begin{preview}
\fcolorbox{ink}{white}{\begin{minipage}{5.4in}
\setlength{\emergencystretch}{2em}
{\Large\bfseries Assessment Card}\par
\textbf{""" + escape_context_tex(label) + r"""}\par
\textit{""" + escape_context_tex(title) + r"""}\par
{\small DOI: """ + escape_context_tex(doi) + r"""}\par
\medskip{\color{ink}\hrule}\medskip
""" + body + r"""
\par\medskip{\color{ink}\hrule}\medskip
{\large\bfseries Verdict:}
\end{minipage}}
\end{preview}\end{document}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contexts", type=Path, default=ROOT / "data/data_all.csv")
    parser.add_argument("--results", type=Path, default=ROOT / "results/chpt6-results.csv")
    parser.add_argument("--metadata", type=Path, default=DEFAULT_METADATA)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "output/accrual-assessment-cards")
    parser.add_argument("--count-only", action="store_true")
    args = parser.parse_args()

    cases = list(accrual_cases(args.contexts, args.results))
    counts = Counter(len(contexts) > 1 for _, _, contexts in cases)
    print(f"{len(cases)} publications ({counts[True]} multiple sentences, "
          f"{counts[False]} multiple matches in one sentence)", flush=True)
    if args.count_only:
        return

    titles = {
        row["DOI"].strip().lower(): unescape(re.sub(r"<[^>]+>", "", row["Title"])).strip()
        for row in read_rows(args.metadata)
    }
    missing = [doi for doi, *_ in cases if not titles.get(doi)]
    if missing:
        parser.error("Missing publication titles for " + ", ".join(missing))

    manifest = []
    with TemporaryDirectory(prefix="accrual-cards-") as directory:
        work = Path(directory)
        for number, (doi, label, contexts) in enumerate(cases, 1):
            source = card_tex(doi, label, titles[doi], contexts)
            (work / "card.tex").write_text(source, encoding="utf-8")
            result = subprocess.run(
                ["xelatex", "-interaction=nonstopmode", "-halt-on-error", "card.tex"],
                cwd=work, capture_output=True, text=True,
            )
            if result.returncode:
                raise RuntimeError(f"LaTeX failed for {doi}\n{result.stdout[-4000:]}")
            stem = f"{number:03d}_" + re.sub(r"[^a-z0-9.-]+", "_", doi)
            subprocess.run(
                ["pdftoppm", "-png", "-singlefile", "-r", "300",
                 str(work / "card.pdf"), str(work / stem)],
                check=True,
            )
            manifest.append({"DOI": doi, "citation": label,
                             "context_ids": " ".join(context_id for context_id, _ in contexts),
                             "verdict": "", "png": stem + ".png"})

        args.output_dir.mkdir(parents=True, exist_ok=True)
        for row in manifest:
            (work / row["png"]).replace(args.output_dir / row["png"])
        with (args.output_dir / "manifest.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=["DOI", "citation", "context_ids", "verdict", "png"])
            writer.writeheader()
            writer.writerows(manifest)


if __name__ == "__main__":
    main()
