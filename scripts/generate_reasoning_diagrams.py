"""Render the current defeasible reasoning diagrams from their TikZ sources."""

import argparse
from pathlib import Path
import re
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SOURCES = Path(__file__).resolve().parent / "diagram-sources"
OUTPUT = ROOT / "output" / "defeasible-reasoning-v1"
DIAGRAMS = (
    "awareness",
    "introduction-only",
    "review",
    "chapter-7-boltzmann",
    "chapter-7-protocol-level",
    "chapter-7-scoped-to-other-steps",
)


def double_inferences(contents):
    contents = re.sub(
        r"(flow/\.style=\{[^\n]+?line width=[\d.]+pt)(\})",
        r"\1\2,\n    inference/.style={flow,line width=.65pt,double=white,double distance=1.5pt}",
        contents,
        count=1,
    )
    return contents.replace(r"\draw[flow]", r"\draw[inference]").replace("r_{1a}", "r_{1}")


def render_composites(output_dir, *, double_arrows=False):
    names = (
        "interaction-averaging-and-other-steps",
        "interaction-protocol-and-averaging",
        "interaction-protocol-and-other-steps",
        "interaction-introduction-only-and-averaging",
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="reasoning-interactions-") as directory:
        work = Path(directory)
        source = SOURCES / "chapter-7-interactions.tex"
        if double_arrows:
            contents = double_inferences(source.read_text(encoding="utf-8"))
            source = work / source.name
            source.write_text(contents, encoding="utf-8")
        result = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", str(source)],
            cwd=work, capture_output=True, text=True,
        )
        if result.returncode:
            raise RuntimeError(f"Could not render interactions:\n{result.stdout[-4000:]}")
        pdf = work / f"{source.stem}.pdf"
        for page, name in enumerate(names, 1):
            output = output_dir / name
            subprocess.run(
                ["pdftoppm", "-f", str(page), "-l", str(page), "-png", "-singlefile",
                 "-r", "300", str(pdf), str(output)], check=True,
            )
            print(output.with_suffix(".png"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--alt", action="store_true", help="Render alternate diagrams without rule summaries")
    parser.add_argument("--composites", action="store_true", help="Render Chapter 7 interaction diagrams")
    parser.add_argument("--v3", action="store_true", help="Render alternate diagrams with double inference arrows")
    args = parser.parse_args()
    alternate = args.alt or args.v3
    version = 3 if args.v3 else 2 if alternate or args.composites else 1
    output_dir = OUTPUT.with_name(f"defeasible-reasoning-v{version}")
    if args.composites:
        render_composites(output_dir, double_arrows=args.v3)
        return
    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="reasoning-diagrams-") as directory:
        work = Path(directory)
        for name in DIAGRAMS:
            source = SOURCES / f"{name}.tex"
            if alternate:
                contents, removed = re.subn(
                    r"^\\node\[rules\].*?;\n", "", source.read_text(encoding="utf-8"),
                    flags=re.MULTILINE | re.DOTALL,
                )
                if removed != 1:
                    raise ValueError(f"Expected one rule summary in {source}, found {removed}")
                source = work / source.name
                contents = contents.replace(r"\draw[flow,attackred,dashed]", r"\draw[flow,attackred]")
                if args.v3:
                    contents = double_inferences(contents)
                    if name == "chapter-7-boltzmann":
                        contents = contents.replace(
                            r"\draw[flow,supportgreen]", r"\draw[inference,supportgreen]"
                        )
                source.write_text(contents, encoding="utf-8")
            result = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                 str(source)],
                cwd=work,
                capture_output=True,
                text=True,
            )
            if result.returncode:
                raise RuntimeError(f"Could not render {name}:\n{result.stdout[-4000:]}")
            filename = "protocol-level-citation" if name == "chapter-7-protocol-level" else name.removeprefix("chapter-7-")
            output = output_dir / filename
            resolution = "220" if name.startswith("chapter-7-") else "200"
            subprocess.run(
                ["pdftoppm", "-png", "-singlefile", "-r", resolution,
                 str(work / f"{name}.pdf"), str(output)],
                check=True,
            )
            print(output.with_suffix(".png"))


if __name__ == "__main__":
    main()
