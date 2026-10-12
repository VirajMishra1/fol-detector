#!/usr/bin/env bash
# Build the thesis PDF.
#   default:  docs/thesis/parts/*.md  ->  docs/thesis/thesis.md  ->  docs/thesis/thesis.pdf
#   --draft:  the October draft docs/thesis/thesis-draft.md -> thesis-draft.pdf (kept for history)
# Needs pandoc (pypandoc_binary in .venv-oct11 provides one) and xelatex
# (on ROAR Collab: `module load texlive/2024`).
set -euo pipefail
cd "$(dirname "$0")/.."
PANDOC="${PANDOC:-$(ls .venv-oct11/lib/python3.12/site-packages/pypandoc/files/pandoc 2>/dev/null || echo pandoc)}"
module load texlive/2024 2>/dev/null || true
HEADER=docs/build/header-thesis.tex
if [[ "${1:-}" == "--draft" ]]; then
  HEADER=docs/build/header.tex
  SRC=docs/thesis/thesis-draft.md; OUT=docs/thesis/thesis-draft.pdf; RES=.
else
  cat docs/thesis/parts/*.md > docs/thesis/thesis.md
  SRC=docs/thesis/thesis.md; OUT=docs/thesis/thesis.pdf; RES=docs/thesis
fi
"$PANDOC" "$SRC" -o "$OUT" --pdf-engine=xelatex --columns=400 --resource-path="$RES:." \
  -V mainfont=LibertinusSerif-Regular.otf \
  -V 'mainfontoptions=BoldFont=LibertinusSerif-Bold.otf,ItalicFont=LibertinusSerif-Italic.otf,BoldItalicFont=LibertinusSerif-BoldItalic.otf' \
  -V monofont=DejaVuSansMono.ttf -V 'monofontoptions=Scale=0.82,BoldFont=DejaVuSansMono-Bold.ttf,ItalicFont=DejaVuSansMono-Oblique.ttf,BoldItalicFont=DejaVuSansMono-BoldOblique.ttf' \
  -V colorlinks=true -V linkcolor=blue -V urlcolor=blue -V toccolor=black \
  --lua-filter=docs/build/vectorfigs.lua --lua-filter=docs/build/shortcaps.lua --lua-filter=docs/build/colwidths.lua --lua-filter=docs/build/floattables.lua -H "$HEADER"
echo "wrote $OUT"
