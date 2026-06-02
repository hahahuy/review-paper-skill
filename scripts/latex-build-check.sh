#!/usr/bin/env bash
# latex-build-check.sh - clean 3-pass LaTeX build with warning summary.
#
# Usage: latex-build-check.sh <paper-dir> [engine]
#   <paper-dir>  Directory containing paper.tex (or main .tex specified via $MAIN)
#   [engine]     lualatex (default), pdflatex, xelatex, or latexmk
#
# Environment:
#   MAIN          override the main .tex filename (default: paper.tex)
#   BIBTEX        run bibtex between passes 1 and 2 (default: 1; set 0 to skip)
#   PAGE_LIMIT    if set, exit non-zero when page count exceeds this number
#
# Exit codes:
#   0  build clean
#   1  bad usage
#   2  compiler error
#   3  undefined cite or reference
#   4  duplicate label
#   5  page limit exceeded

set -u

PAPER_DIR="${1:-}"
ENGINE="${2:-lualatex}"
MAIN="${MAIN:-paper.tex}"
BIBTEX="${BIBTEX:-1}"

if [[ -z "$PAPER_DIR" ]]; then
  echo "usage: $0 <paper-dir> [engine]" >&2
  exit 1
fi
if [[ ! -d "$PAPER_DIR" ]]; then
  echo "error: paper-dir '$PAPER_DIR' is not a directory" >&2
  exit 1
fi
if [[ ! -f "$PAPER_DIR/$MAIN" ]]; then
  echo "error: main file '$MAIN' not found in '$PAPER_DIR'" >&2
  exit 1
fi

cd "$PAPER_DIR" || exit 1
BASE="${MAIN%.tex}"

echo "=== latex-build-check ==="
echo "paper-dir: $PAPER_DIR"
echo "engine: $ENGINE"
echo "main: $MAIN"
echo "bibtex: $BIBTEX"

echo "--- cleaning aux files ---"
rm -f "$BASE".aux "$BASE".bbl "$BASE".blg "$BASE".log "$BASE".out "$BASE".toc "$BASE".lof "$BASE".lot "$BASE".fls "$BASE".fdb_latexmk "$BASE".synctex.gz

run_pass() {
  local pass=$1
  echo "--- pass $pass: $ENGINE ---"
  if ! "$ENGINE" -interaction=nonstopmode "$MAIN" > "/tmp/${BASE}-pass-${pass}.log" 2>&1; then
    echo "compiler error on pass $pass" >&2
    grep -E '^! ' "/tmp/${BASE}-pass-${pass}.log" | head -5 >&2
    exit 2
  fi
}

run_pass 1
if [[ "$BIBTEX" == "1" ]] && [[ -f "$BASE.aux" ]] && grep -q '\\bibdata' "$BASE.aux"; then
  echo "--- bibtex ---"
  bibtex "$BASE" > "/tmp/${BASE}-bibtex.log" 2>&1 || true
fi
run_pass 2
run_pass 3

echo "--- warning summary ---"
LOG="$BASE.log"

if grep -E '^! ' "$LOG" >/dev/null 2>&1; then
  echo "FAIL: compiler errors"
  grep -E '^! ' "$LOG" | head -5
  exit 2
fi

UNDEFINED=$(grep -cE "(Citation|Reference) [\`'].*[\`'] (on page [0-9]+ )?undefined" "$LOG" 2>/dev/null || echo 0)
if [[ "$UNDEFINED" -gt 0 ]]; then
  echo "FAIL: $UNDEFINED undefined citation/reference warnings"
  grep -E "(Citation|Reference) .* undefined" "$LOG" | head -10
  exit 3
fi

DUP=$(grep -c "multiply defined" "$LOG" 2>/dev/null || echo 0)
if [[ "$DUP" -gt 0 ]]; then
  echo "FAIL: $DUP duplicate-label warnings"
  grep "multiply defined" "$LOG" | head -10
  exit 4
fi

if [[ -f "$BASE.pdf" ]] && command -v pdfinfo >/dev/null 2>&1; then
  PAGES=$(pdfinfo "$BASE.pdf" 2>/dev/null | awk '/^Pages:/ {print $2}')
  SIZE=$(pdfinfo "$BASE.pdf" 2>/dev/null | awk -F': ' '/^File size:/ {print $2}')
  echo "PASS: $BASE.pdf  pages=$PAGES  size=$SIZE"
  if [[ -n "${PAGE_LIMIT:-}" ]] && [[ "$PAGES" -gt "$PAGE_LIMIT" ]]; then
    echo "FAIL: page count $PAGES exceeds limit $PAGE_LIMIT"
    exit 5
  fi
else
  echo "PASS: build completed (pdfinfo unavailable; cannot report page count)"
fi

OVERFULL=$(grep -cE "Overfull \\\\hbox" "$LOG" 2>/dev/null || echo 0)
UNDERFULL=$(grep -cE "Underfull \\\\[hv]box" "$LOG" 2>/dev/null || echo 0)
if [[ "$OVERFULL" -gt 0 ]]; then
  echo "INFO: $OVERFULL overfull hbox warnings (review separately)"
fi
if [[ "$UNDERFULL" -gt 0 ]]; then
  echo "INFO: $UNDERFULL underfull hbox/vbox warnings (usually safe to ignore)"
fi

exit 0
