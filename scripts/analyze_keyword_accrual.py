"""Synthesize reviewed citation reasons for multi-context Chapter 7 publications.

Run after extracting ML_input_data/data_all.csv from Zenodo record 14166498.
The review uses only Citation context (sent). It records citation scope and
shared evidence; the program joins, validates, and synthesizes the review.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from html import escape
import json
from pathlib import Path
import re

from generate_keyword_assessment_cards import ROOT, assess_context, read_rows, render_png, synthesize


SCOPE = {
    "P": "Protocol use",
    "Z": "Averaging-step use",
    "O": "Other operation",
    "U": "Background or unclear",
}


def accrue(tags):
    protocol = [cc for cc, scope in tags.items() if scope == "P"]
    averaging = [cc for cc, scope in tags.items() if scope == "Z"]
    if protocol and averaging:
        return (
            "Convergent routes",
            f"{', '.join(protocol)} supports protocol use and can reach the step claim through the transitive use rule. "
            f"{', '.join(averaging)} supplies direct step evidence. "
            "Both contexts describe the same workflow and share that evidential basis.",
        )
    if averaging:
        detail = (
            "The sentences elaborate one reported procedure and support a single reason."
            if len(averaging) > 1 else "The remaining contexts provide no separate route to this claim."
        )
        return "Direct step evidence", f"Step-use evidence from {', '.join(averaging)}. {detail}"
    if protocol:
        detail = (
            "The reviewed sentences describe the same workflow, yielding one protocol-use reason."
            if len(protocol) > 1 else "The remaining contexts give no second route to the step-use claim."
        )
        return "Protocol evidence only", f"Protocol-use evidence from {', '.join(protocol)}. {detail}"
    return "Step use unresolved", "The reviewed contexts give no qualifying route to WJH averaging-step use."


def table_row(doi, label, contexts, review):
    tags = review["contexts"]
    assessment = [assess_context(row["Citation context (sent)"].strip(), i)
                  for i, row in enumerate(contexts, 1)]
    verdict, _ = synthesize([kinds for kinds, _ in assessment])
    status, synthesis = accrue(tags)
    evidence = []
    for row, (_, block) in zip(contexts, assessment):
        cc = row["CC_ID"]
        sentence = block.split("<blockquote>", 1)[1].split("</blockquote>", 1)[0]
        evidence.append(
            f"<details><summary>{escape(cc)} · {SCOPE[tags[cc]]}</summary>"
            f"<blockquote>{sentence}</blockquote></details>"
        )
    filename = re.sub(r"[^a-z0-9.-]+", "_", doi) + ".html"
    return status, (
        f'<tr><th scope="row"><a href="../keyword-assessment-cards/{filename}">{escape(label)}</a>'
        f'<br><small>{escape(doi)}</small></th>'
        f"<td>{''.join(evidence)}</td><td>{escape(verdict)}</td>"
        f"<td><strong>{escape(status)}</strong><p>{escape(synthesis)}</p></td>"
        f"<td>{escape(review['note'])}</td></tr>"
    )


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--contexts", type=Path, default=ROOT / "data/data_all.csv")
    parser.add_argument("--output", type=Path,
                        default=ROOT / "output/keyword-accrual/multi-context-analysis.html")
    parser.add_argument("--example-png", type=Path, help="Write the convergent example as a 300 dpi PNG")
    args = parser.parse_args()
    base = {row["DOI"].strip().lower(): row["citation_label"]
            for row in read_rows(ROOT / "results/chpt6-results.csv") if row["verdict"] == "at risk"}
    groups = defaultdict(list)
    for row in read_rows(args.contexts):
        doi = row["DOI"].strip().lower()
        if doi in base and row["Citation context (sent)"].strip():
            groups[doi].append(row)
    multi = {doi: rows for doi, rows in groups.items() if len(rows) > 1}
    reviews = json.loads((ROOT / "results/chpt7-accrual-annotations.json").read_text())
    by_ids = {frozenset(review["contexts"]): review for review in reviews}
    expected = {frozenset(row["CC_ID"] for row in rows) for rows in multi.values()}
    if set(by_ids) != expected or len(reviews) != len(multi):
        raise ValueError("Review annotations must cover each multi-context publication exactly once")
    if any(scope not in SCOPE for review in reviews for scope in review["contexts"].values()):
        raise ValueError("Unrecognized citation scope in review annotations")

    analyzed = [
        table_row(doi, base[doi], rows, by_ids[frozenset(row["CC_ID"] for row in rows)])
        for doi, rows in multi.items()
    ]
    counts = Counter(status for status, _ in analyzed)
    summary = "".join(f"<li>{escape(status)}: {count}</li>" for status, count in sorted(counts.items()))
    table = "\n".join(row for _, row in analyzed)
    html = f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Accrual across citation contexts</title>
<style>
body {{ margin: 2rem; color: #243746; font: 16px/1.5 system-ui, sans-serif; }}
table {{ width: 100%; border-collapse: collapse; }}
th, td {{ text-align: left; vertical-align: top; padding: .65rem; border: 1px solid #bccad1; }}
thead th {{ background: #edf2f5; }}
tbody th {{ min-width: 10rem; }}
p {{ margin: .35rem 0; }}
h1 {{ margin-bottom: .4rem; }}
summary {{ cursor: pointer; }}
blockquote {{ margin: .4rem 0 .7rem; min-width: 12rem; white-space: pre-wrap; }}
mark.elevating {{ background: #f7d6cb; }}
mark.reducing {{ background: #dceee2; }}
.table-wrap {{ overflow-x: auto; }}
</style>
<h1>Accrual across citation contexts</h1>
<p>{len(multi)} publications and {sum(map(len, multi.values()))} citation-context sentences.
Each context can be expanded to inspect its sentence and keyword matches.</p>
<ul>{summary}</ul>
<p>The keyword verdict uses Chapter 7 triage rules. The accrual column synthesizes
reviewed reasons for protocol use or averaging-step use. An attribution based on
a sentence alone can remain unresolved. The analysis assigns no numerical strength
and makes no determination about whether the original Script D was executed.</p>
<div class="table-wrap">
<table>
<thead><tr><th>Publication</th><th>Reviewed contexts</th><th>Keyword verdict</th>
<th>Accrual</th><th>Review rationale</th></tr></thead>
<tbody>{table}</tbody>
</table>
</div>
</html>
"""
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(html, encoding="utf-8")
    print(f"{args.output} ({len(multi)} publications): {dict(counts)}")
    if args.example_png:
        doi = "10.1021/acs.joc.8b03028"
        rows = multi[doi]
        review = by_ids[frozenset(row["CC_ID"] for row in rows)]
        args.example_png.parent.mkdir(parents=True, exist_ok=True)
        tags = {f"Context {i}": review["contexts"][row["CC_ID"]]
                for i, row in enumerate(rows, 1)}
        render_png(doi, base[doi], [row["Citation context (sent)"].strip() for row in rows],
                   args.example_png, reviewed_synthesis=accrue(tags)[1])
        print(args.example_png)


if __name__ == "__main__":
    main()
