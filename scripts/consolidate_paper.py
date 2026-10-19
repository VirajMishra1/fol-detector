"""Inline the current paper sources and compiled bibliography for Overleaf.

First build docs/paper/main.tex with latexmk so main.bbl is current, then run
python3 scripts/consolidate_paper.py and build docs/paper/v2main.tex.
Template packages and the four PDF figures remain external dependencies.
"""

from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1] / "docs" / "paper"


def flatten(text, ancestors=()):
    def replace(match):
        name = match.group(1)
        path = ROOT / (name if Path(name).suffix else name + ".tex")
        if path in ancestors:
            raise ValueError(f"Recursive input: {path}")
        relative = path.relative_to(ROOT)
        return (f"% Begin {relative}\n"
                + flatten(path.read_text(), ancestors + (path,))
                + f"\n% End {relative}\n")

    return re.sub(r"\\input\{([^}]+)\}", replace, text)


def main() -> None:
    text = flatten((ROOT / "main.tex").read_text())
    text = text.replace(r"\bibliographystyle{apalike}",
                        "% Bibliography formatted using apalike and embedded below.")
    text = text.replace(r"\bibliography{references}",
                        "\n" + (ROOT / "main.bbl").read_text() + "\n")
    if re.search(r"\\(?:input|bibliography)\{", text):
        raise ValueError("Unresolved source or bibliography inclusion")
    header = (
        "% Consolidated paper: sections, tables, TikZ, prompts, and bibliography are embedded.\n"
        "% Upload to the existing Overleaf project and select v2main.tex as Main document.\n"
        "% Keep the template files and four PDFs in paper-content/figures/.\n"
        "% Edit the embedded thebibliography here; references.bib is not loaded.\n"
        "% Regenerate from current sources with scripts/consolidate_paper.py after building main.tex.\n"
    )
    (ROOT / "v2main.tex").write_text(header + text)
    print(f"Wrote {ROOT / 'v2main.tex'}")


if __name__ == "__main__":
    main()
