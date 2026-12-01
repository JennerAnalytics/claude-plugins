#!/usr/bin/env bash
# Run every test_*.sas and test_*.jenner program in a folder, each in its own jenner process,
# from the current folder (normally the project root).
# Usage: run-tests.sh [tests-dir] [out-dir]
# A test passes when jenner exits 0 and its log has no ERROR line.
set -uo pipefail

dir="${1:-tests}"
out="${2:-out/tests}"
jenner_bin="${JENNER:-jenner}"

if ! command -v "$jenner_bin" >/dev/null 2>&1; then
    echo "jenner was not found on PATH. Install Jenner or set JENNER to its path." >&2
    exit 127
fi

mkdir -p "$out"
pass=0
fail=0
failed=()

shopt -s nullglob
tests=("$dir"/test_*.sas "$dir"/test_*.jenner)
if [ ${#tests[@]} -eq 0 ]; then
    echo "no test_*.sas or test_*.jenner files in $dir" >&2
    exit 1
fi

for t in "${tests[@]}"; do
    name="$(basename "${t%.*}")"
    log="$out/$name.log"
    "$jenner_bin" "$t" -log "$log" -print "$out/$name.lst" >/dev/null 2>&1
    code=$?
    first_error=$(grep -m1 '^ERROR' "$log" 2>/dev/null)
    if [ "$code" -eq 0 ] && [ -z "$first_error" ]; then
        echo "PASS  $name"
        pass=$((pass + 1))
    else
        echo "FAIL  $name (exit $code) ${first_error}"
        fail=$((fail + 1))
        failed+=("$log")
    fi
done

echo
echo "$pass passed, $fail failed"
for l in "${failed[@]}"; do
    echo "log: $l"
done
[ "$fail" -eq 0 ]
