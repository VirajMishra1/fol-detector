#!/usr/bin/env bash
# Build docs/progress-report.pdf from docs/progress-report.md.
# Needs pandoc (e.g. `pip install pypandoc_binary`, then PANDOC=<site-packages>/pypandoc/files/pandoc)
# and xelatex (on ROAR Collab: `module load texlive/2024`).
set -euo pipefail
cd "$(dirname "$0")/.."
PANDOC="${PANDOC:-pandoc}"
module load texlive/2024 2>/dev/null || true
"$PANDOC" docs/progress-report.md -o docs/progress-report.pdf --pdf-engine=xelatex --columns=400 \
  -V mainfont=LibertinusSerif-Regular.otf \
  -V 'mainfontoptions=BoldFont=LibertinusSerif-Bold.otf,ItalicFont=LibertinusSerif-Italic.otf,BoldItalicFont=LibertinusSerif-BoldItalic.otf' \
  -V monofont=DejaVuSansMono.ttf -V 'monofontoptions=Scale=0.82,BoldFont=DejaVuSansMono-Bold.ttf' \
  -V colorlinks=true -V linkcolor=blue -V urlcolor=blue -V toccolor=black \
  --lua-filter=docs/build/colwidths.lua -H docs/build/header.tex
echo "wrote docs/progress-report.pdf"
