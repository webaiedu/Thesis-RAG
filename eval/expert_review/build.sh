#!/usr/bin/env bash
# Rebuilds the expert-review document of the benchmark questions (Word + PDF copy).
#   eval/expert_review/build.sh [output-folder]      (default: planning/documents/question-set)
# make_data.py stops if the scoring page's questions and the test sets differ in any way.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; OUT="${1:-$HERE/../../planning/documents/question-set}"
export PATH="$HOME/.local/node-v22.20.0-linux-arm64/bin:$PATH"
[ -d "$HERE/node_modules/docx" ] || (cd "$HERE" && npm install --silent)
python3 "$HERE/make_data.py"
F="$OUT/AinSutro_Legal_Question_Set_Expert_Review.docx"
node "$HERE/build_doc.js" "$F"
(cd "$OUT" && zip -d "$F" '*/' >/dev/null 2>&1 || true)
soffice --headless --convert-to pdf --outdir "$OUT" "$F" >/dev/null 2>&1
pdfinfo "${F%.docx}.pdf" | grep Pages
