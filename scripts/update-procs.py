#!/usr/bin/env python3
"""Regenerate the procedure list in the jenner-sas skill from `jenner studio procs`.

Rewrites the generated block in SKILL.md and the whole of references/procs.md, and
checks that every procedure named in backticks in references/choosing-procs.md exists.

    python3 scripts/update-procs.py                 # uses `jenner` on PATH
    python3 scripts/update-procs.py --jenner PATH   # a specific binary
    python3 scripts/update-procs.py --check         # exit 1 if anything is out of date
"""

import argparse
import json
import re
import subprocess
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "plugins" / "jenner-studio" / "skills" / "jenner-sas"
SKILL = SKILL_DIR / "SKILL.md"
PROCS_MD = SKILL_DIR / "references" / "procs.md"
CHOOSING = SKILL_DIR / "references" / "choosing-procs.md"
BEGIN = "<!-- BEGIN GENERATED PROC LIST (scripts/update-procs.py) -->"
END = "<!-- END GENERATED PROC LIST -->"
STUB_REASONS = {
    "FEDSQL": "not available in this release; use PROC FSQL, which runs one query over several sources",
}


def load_procs(jenner: str) -> list[dict]:
    out = subprocess.run(
        [jenner, "studio", "procs"], check=True, capture_output=True, text=True
    ).stdout
    data = json.loads(out)
    if data.get("schema") != "jenner-studio/procs/1":
        sys.exit(f"unexpected schema from `{jenner} studio procs`: {data.get('schema')}")
    return sorted(data["procs"], key=lambda p: p["name"])


def skill_block(procs: list[dict]) -> str:
    usable = [p for p in procs if p["status"] != "stub"]
    names = ", ".join(p["name"] for p in usable)
    limited = [p["name"] for p in usable if p["status"] != "implemented"]
    stubs = [p["name"] for p in procs if p["status"] == "stub"]
    lines = [BEGIN, f"{len(usable)} procedures:", ""]
    lines += textwrap.wrap(names, width=90, break_on_hyphens=False)
    if limited:
        lines += [""]
        lines += textwrap.wrap(
            "With limits (see `references/procs.md`): " + ", ".join(limited) + ".",
            width=90,
            break_on_hyphens=False,
        )
    if stubs:
        lines += [""]
        lines += textwrap.wrap(
            "Not available in this release (see `references/procs.md`): "
            + ", ".join(stubs)
            + ".",
            width=90,
            break_on_hyphens=False,
        )
    lines.append(END)
    return "\n".join(lines)


def procs_page(procs: list[dict]) -> str:
    limited = [p for p in procs if p["status"] != "implemented"]
    out = [
        "# Procedures in Jenner",
        "",
        "Generated from `jenner studio procs` by `scripts/update-procs.py` in the plugin",
        "repository. Run `jenner studio procs` to see the list for the installed version.",
        "",
        f"{len(procs)} procedures. All but those marked `stub` accept their SAS syntax. A",
        "step that uses an option Jenner does not support stops with an ERROR naming it.",
        "",
        "## Procedures with known limits",
        "",
        "| Procedure | Status | Limits |",
        "|---|---|---|",
    ]
    for p in limited:
        default = STUB_REASONS.get(
            p["name"],
            "not available in this release" if p["status"] == "stub" else "only partly implemented",
        )
        reason = (p.get("reason") or default).replace("|", "/").replace("\n", " ")
        out.append(f"| {p['name']} | {p['status']} | {reason} |")
    out += ["", "## All procedures", ""]
    out += [f"- {p['name']}" for p in procs]
    return "\n".join(out) + "\n"


def check_choosing(names: set[str]) -> list[str]:
    text = CHOOSING.read_text()
    mentioned = set(re.findall(r"`([A-Z][A-Z0-9_]+)`", text))
    return sorted(mentioned - names)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jenner", default="jenner")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    procs = load_procs(args.jenner)
    names = {p["name"] for p in procs}

    skill_text = SKILL.read_text()
    pattern = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END), re.S)
    if not pattern.search(skill_text):
        sys.exit(f"generated-list markers not found in {SKILL}")
    new_skill = pattern.sub(lambda _: skill_block(procs), skill_text)
    new_page = procs_page(procs)

    problems = []
    unknown = check_choosing(names)
    if unknown:
        problems.append(
            "choosing-procs.md names procedures Jenner does not list: " + ", ".join(unknown)
        )

    if args.check:
        if new_skill != skill_text:
            problems.append("SKILL.md procedure list is out of date")
        if not PROCS_MD.exists() or PROCS_MD.read_text() != new_page:
            problems.append("references/procs.md is out of date")
        for p in problems:
            print(f"FAIL: {p}")
        if not problems:
            print(f"OK: {len(procs)} procedures, lists up to date")
        return 1 if problems else 0

    SKILL.write_text(new_skill)
    PROCS_MD.write_text(new_page)
    print(f"wrote {len(procs)} procedures to {SKILL.name} and {PROCS_MD.name}")
    for p in problems:
        print(f"FAIL: {p}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
