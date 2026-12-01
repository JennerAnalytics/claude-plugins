#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
skill_parent="$root/plugins/jenner-studio/skills"

mkdir -p "$root/dist"
cd "$skill_parent"
for skill in jenner-studio-api jenner-sas; do
    out="$root/dist/$skill.zip"
    rm -f "$out"
    zip -r -X -q "$out" "$skill" -x '*.DS_Store'
    echo "$out"
done
