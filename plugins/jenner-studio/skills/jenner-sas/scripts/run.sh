#!/usr/bin/env bash
# Run one SAS-language program with jenner and summarize its log.
# Usage: run.sh <program.sas|program.jenner> [out-dir] [extra jenner options...]
# Writes <out-dir>/<name>.log and <name>.lst (default out-dir: ./out) and exits with
# jenner's exit code: 0 with no ERROR or WARNING, 1 for WARNINGs, 2 for an ERROR.
set -uo pipefail

if [ $# -lt 1 ]; then
    echo "usage: run.sh <program> [out-dir] [jenner options...]" >&2
    exit 64
fi

prog="$1"
out="${2:-out}"
shift $(($# < 2 ? $# : 2))

jenner_bin="${JENNER:-jenner}"
if ! command -v "$jenner_bin" >/dev/null 2>&1; then
    echo "jenner was not found on PATH. Install Jenner or set JENNER to its path." >&2
    exit 127
fi

mkdir -p "$out"
name="$(basename "${prog%.*}")"
log="$out/$name.log"
lst="$out/$name.lst"

"$jenner_bin" "$prog" -log "$log" -print "$lst" "$@"
code=$?

errors=$(grep -c '^ERROR' "$log" 2>/dev/null)
warnings=$(grep -c '^WARNING' "$log" 2>/dev/null)
suspicious='uninitialized|values have been converted|Missing values were generated|Invalid data|Invalid argument|Invalid numeric data|repeats of BY values|Division by zero|format was too small|stopped processing|may be incomplete|did not converge|not positive definite|singular|separation'

echo "program:  $prog"
echo "exit:     $code"
echo "log:      $log"
echo "listing:  $lst ($(wc -l <"$lst" 2>/dev/null | tr -d ' ') lines)"
echo "errors:   ${errors:-0}"
echo "warnings: ${warnings:-0}"

if [ "${errors:-0}" -gt 0 ] || [ "${warnings:-0}" -gt 0 ]; then
    echo
    echo "--- ERROR and WARNING lines (first 40)"
    grep -n -E '^(ERROR|WARNING)' "$log" | head -40
fi

notes=$(grep -n -i -E "$suspicious" "$log" | grep -v -E '^[0-9]+:(ERROR|WARNING)' | head -40)
if [ -n "$notes" ]; then
    echo
    echo "--- NOTEs that usually mean a problem (first 40)"
    echo "$notes"
fi

echo
echo "--- data sets written"
grep -E '^NOTE: The data set .* has [0-9]+ observations' "$log" | sed 's/^NOTE: //' | head -40

exit "$code"
