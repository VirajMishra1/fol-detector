#!/bin/bash
# Compile the consolidated candidate; original thesis and report PDFs stay intact.
set -euo pipefail
cd "$(dirname "$0")/.."
module load texlive/2024
PANDOC="${PANDOC:-${PWD}/.venv-oct11/lib/python3.12/site-packages/pypandoc/files/pandoc}"
"${PANDOC}" docs/advisor-package-oct11.md -o docs/advisor-package-oct11.pdf \
  --pdf-engine=xelatex --columns=400 \
  -V mainfont=LibertinusSerif-Regular.otf \
  -V 'mainfontoptions=BoldFont=LibertinusSerif-Bold.otf,ItalicFont=LibertinusSerif-Italic.otf,BoldItalicFont=LibertinusSerif-BoldItalic.otf' \
  -V monofont=DejaVuSansMono.ttf -V 'monofontoptions=Scale=0.82,BoldFont=DejaVuSansMono-Bold.ttf' \
  -V colorlinks=true -V linkcolor=blue -V urlcolor=blue -V toccolor=black \
  --lua-filter=docs/build/colwidths.lua -H docs/build/header.tex
./.venv-oct11/bin/python - <<'PY'
import hashlib, json
from pathlib import Path
p=Path('docs/advisor-package-oct11.manifest.json')
m=json.loads(p.read_text()); pdf=Path('docs/advisor-package-oct11.pdf')
m['pdf_sha256']=hashlib.sha256(pdf.read_bytes()).hexdigest()
m['pdf_bytes']=pdf.stat().st_size
p.write_text(json.dumps(m, indent=2)+'\n')
print('Built', pdf, 'status:', m['status'])
PY
