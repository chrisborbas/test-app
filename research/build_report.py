#!/usr/bin/env python3
"""Build research/report.html: the findings as one sortable, searchable page.

Takes the page in report.template.html and puts the data files from
research/data inside it, so the result is a single file that opens straight
from disk, by email, or anywhere else, with no server and no other files.

Usage:
    python3 research/build_report.py

Run it again after any of the build_*.py or analyze_*.py scripts.

Standard library only.
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "report.template.html")
OUT = os.path.join(HERE, "report.html")
DATA = os.path.join(HERE, "data")
SLOT = '<script id="report-data" type="application/json"></script>'
FILES = [
    "summary.json", "competition_checks.csv", "families.csv", "templates.csv", "candidates.csv",
    "reddit_top.csv", "stackexchange_top.csv", "hn_top.csv", "ai_openings.csv", "ai_jobs.csv",
]


def main() -> int:
    with open(TEMPLATE, encoding="utf-8") as fh:
        page = fh.read()
    if SLOT not in page:
        sys.exit(f"{TEMPLATE} has no data slot: expected {SLOT}")

    bundle, missing = {}, []
    for name in FILES:
        path = os.path.join(DATA, name)
        if not os.path.exists(path):
            missing.append(name)
            continue
        with open(path, encoding="utf-8", newline="") as fh:
            bundle[name] = fh.read()

    # "<" is written as < so nothing in the data can close the script element early.
    payload = json.dumps(bundle, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    page = page.replace(SLOT, f'<script id="report-data" type="application/json">{payload}</script>')
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(page)

    for name in missing:
        print(f"  (no {name} yet: its table will say so)")
    print(f"wrote {OUT} ({os.path.getsize(OUT) / 1e6:.1f} MB, {len(bundle)} data files inside)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
