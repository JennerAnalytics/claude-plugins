#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
skill_parent="$root/plugins/jenner-studio/skills"
out="$root/dist/jenner-studio-api.zip"

mkdir -p "$root/dist"
rm -f "$out"
cd "$skill_parent"
zip -r -X -q "$out" jenner-studio-api -x '*.DS_Store'
echo "$out"
