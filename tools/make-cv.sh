#!/bin/zsh
# Reprint cv.pdf from the Info page (one A4 page). Needs Google Chrome.
#   zsh tools/make-cv.sh
set -e
cd "$(dirname "$0")/.."
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
[[ -x "$CHROME" ]] || { echo "Google Chrome is needed to print the PDF."; exit 1; }
PORT=4318
python3 -m http.server $PORT >/dev/null 2>&1 &
SERVER=$!
trap 'kill $SERVER 2>/dev/null' EXIT
sleep 1
PROFILE=$(mktemp -d)
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --user-data-dir="$PROFILE" \
  --virtual-time-budget=8000 --print-to-pdf="$PWD/cv.pdf" "http://localhost:$PORT/?pdf=$RANDOM#info" >/dev/null 2>&1
rm -rf "$PROFILE"
PAGES=$(python3 -c "import re;print(len(re.findall(rb'/Type\s*/Page[^s]',open('cv.pdf','rb').read())))")
echo "cv.pdf written: $PAGES page(s)"
[[ "$PAGES" == "1" ]] || echo "Warning: the CV runs over one page. Shorten the Info content or tighten the @media print styles."
