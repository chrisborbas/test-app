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

import csv
import html
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "report.template.html")
OUT = os.path.join(HERE, "report.html")
DATA = os.path.join(HERE, "data")
SLOT = '<script id="report-data" type="application/json"></script>'
TOP10_SLOT = "<!--TOP10-->"
TOP10_FIELDS = [
    ("who_pays", "Who pays"), ("price_today", "What people pay today"),
    ("search_evidence", "Search evidence"), ("community_evidence", "Community evidence"),
    ("main_rivals", "Main rivals"), ("way_in", "Way in"), ("main_risk", "Main risk"),
]
FILES = [
    "summary.json", "competition_checks.csv", "families.csv", "templates.csv", "candidates.csv",
    "reddit_top.csv", "stackexchange_top.csv", "hn_top.csv", "ai_openings.csv", "ai_jobs.csv",
]


def top10_html() -> str:
    """The ranked list is plain HTML, so it shows even where scripts do not run."""
    path = os.path.join(DATA, "top10.csv")
    if not os.path.exists(path):
        return ""
    items = []
    with open(path, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            facts = "".join(
                f"<div><dt>{label}</dt><dd>{html.escape(row[key])}</dd></div>" for key, label in TOP10_FIELDS
            )
            items.append(
                f'<li><h3><span class="rank">{html.escape(row["rank"])}</span><span>{html.escape(row["app"])}</span></h3>'
                f'<p class="problem">{html.escape(row["problem"])}</p><dl>{facts}</dl></li>'
            )
    return '<ol class="top10">' + "".join(items) + "</ol>"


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
    page = page.replace(TOP10_SLOT, top10_html())
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(page)

    for name in missing:
        print(f"  (no {name} yet: its table will say so)")
    print(f"wrote {OUT} ({os.path.getsize(OUT) / 1e6:.1f} MB, {len(bundle)} data files inside)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
