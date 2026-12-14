#!/usr/bin/env python3
"""Mine Stack Exchange sites for questions with a lot of views and no good answer.

Every Stack Exchange question records how many times it has been viewed, and
most of those views arrive from Google. So a question with 80,000 views and no
accepted answer is a search query with proven traffic where the best page on
the internet is a thread that never solved it.

Sites mined by default:
  softwarerecs  - "Software Recommendations": people describing software they
                  need and cannot find. Close to a ready-made idea list.
  webapps       - people stuck trying to make Gmail / Sheets / YouTube / etc. do
                  something they do not do.
  money         - personal finance: "how do I work out ..." questions, i.e.
                  calculators nobody has built clearly enough.
  freelancing   - pricing, contracts, getting paid.
Any other site name works too (diy, law, travel, parenting, cooking, ...).

This reads the public data dumps (archive.org/details/stackexchange) rather
than the live API, because the API allows only 300 requests a day per IP and
shared/cloud IPs are usually already over that. The dump is a snapshot; the
script prints the date of the newest question it contains.

Usage:
    python3 research/mine_stackexchange.py                       # default sites
    python3 research/mine_stackexchange.py --sites money,diy,law

Output: research/data/raw/stackexchange.jsonl (rewritten on each run).

Needs:  pip install py7zr
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.join(HERE, "data", "raw", "stackexchange.jsonl")
DEFAULT_CACHE = os.path.join(HERE, "data", "cache", "stackexchange")
DUMP_URL = "https://archive.org/download/stackexchange/{site}.stackexchange.com.7z"
DEFAULT_SITES = "softwarerecs,webapps,money,freelancing"


def download(site: str, cache_dir: str) -> str:
    os.makedirs(cache_dir, exist_ok=True)
    path = os.path.join(cache_dir, f"{site}.7z")
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return path
    url = DUMP_URL.format(site=site)
    print(f"  downloading {url}", flush=True)
    tmp = path + ".part"
    with urllib.request.urlopen(url, timeout=120) as resp, open(tmp, "wb") as fh:
        shutil.copyfileobj(resp, fh, length=1 << 20)
    os.replace(tmp, path)
    return path


def extract_posts(archive: str, workdir: str) -> str:
    try:
        import py7zr
    except ImportError:
        sys.exit("This script needs py7zr:  pip install py7zr")
    with py7zr.SevenZipFile(archive, "r") as zf:
        zf.extract(path=workdir, targets=["Posts.xml"])
    return os.path.join(workdir, "Posts.xml")


def parse_tags(raw: str) -> list[str]:
    # Dumps store tags as "<a><b>" (older) or "|a|b|" (newer).
    raw = raw.replace("><", "|").strip("<>|")
    return [t for t in raw.split("|") if t]


def questions(posts_xml: str, site: str, snapshot_year: float):
    for _, row in ET.iterparse(posts_xml, events=("end",)):
        if row.tag != "row":
            continue
        if row.get("PostTypeId") == "1":
            created = row.get("CreationDate", "")[:10]
            views = int(row.get("ViewCount") or 0)
            try:
                age = max(snapshot_year - (int(created[:4]) + int(created[5:7]) / 12.0), 0.25)
            except ValueError:
                age = 1.0
            yield {
                "source": "stackexchange",
                "site": site,
                "id": row.get("Id"),
                "title": row.get("Title") or "",
                "tags": parse_tags(row.get("Tags") or ""),
                "views": views,
                "views_per_year": round(views / age),
                "score": int(row.get("Score") or 0),
                "answers": int(row.get("AnswerCount") or 0),
                "accepted": row.get("AcceptedAnswerId") is not None,
                "closed": row.get("ClosedDate") is not None,
                "created": created,
                "url": f"https://{site}.stackexchange.com/q/{row.get('Id')}",
            }
        row.clear()


def newest_date(posts_xml: str) -> str:
    newest = ""
    for _, row in ET.iterparse(posts_xml, events=("end",)):
        if row.tag == "row":
            newest = max(newest, row.get("CreationDate", "")[:10])
            row.clear()
    return newest


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--sites", default=DEFAULT_SITES, help=f"comma-separated site names (default: {DEFAULT_SITES})")
    ap.add_argument("--min-views", type=int, default=1000)
    ap.add_argument("--cache", default=DEFAULT_CACHE, help="where downloaded dumps are kept")
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args()

    rows = []
    for site in [s.strip() for s in args.sites.split(",") if s.strip()]:
        archive = download(site, args.cache)
        with tempfile.TemporaryDirectory() as workdir:
            posts_xml = extract_posts(archive, workdir)
            newest = newest_date(posts_xml)
            snapshot_year = int(newest[:4]) + int(newest[5:7]) / 12.0
            kept = total = 0
            for q in questions(posts_xml, site, snapshot_year):
                total += 1
                if q["views"] >= args.min_views:
                    rows.append(q)
                    kept += 1
        print(f"  {site}: {total} questions, {kept} with >= {args.min_views} views, newest {newest}", flush=True)

    # Unmet demand first: unanswered or unaccepted, ordered by how fast they collect views.
    rows.sort(key=lambda q: (q["accepted"], -q["views_per_year"]))
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        for q in rows:
            fh.write(json.dumps(q, ensure_ascii=False) + "\n")
    print(f"done: {len(rows)} questions -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
