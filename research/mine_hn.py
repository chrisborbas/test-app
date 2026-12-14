#!/usr/bin/env python3
"""Mine Hacker News "Ask HN" threads where people describe a problem or ask
for a tool that does not seem to exist.

Uses the public Algolia HN Search API (no key). Points and comment counts are
the demand signal: an "Is there a tool for X?" thread with 150 comments means a
lot of people have the same problem and nobody had a ready answer.

Usage:
    python3 research/mine_hn.py                 # last 3 years, default phrases
    python3 research/mine_hn.py --years 1 --min-points 5
    python3 research/mine_hn.py --phrase '"invoice"' --phrase '"spreadsheet"'

Output: research/data/raw/hn.jsonl (rewritten on each run).

Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.join(HERE, "data", "raw", "hn.jsonl")
API = "https://hn.algolia.com/api/v1/search"

# Quoted phrases are matched exactly by Algolia.
PHRASES = [
    # asking for something that should exist
    '"is there a tool"', '"is there an app"', '"is there a service"', '"is there a site"',
    '"is there a website"', '"is there software"', '"is there a way"', '"is there any"',
    '"is there a good"', '"is there a simple"', '"is there an open source"',
    '"are there any"', '"does anyone know"', '"looking for a"', '"looking for an"',
    '"recommend a"', '"recommendations for"', '"what tool"', '"which tool"', '"best tool"',
    '"best way to"', '"best app"', '"tool for"', '"app for"', '"software for"',
    # how people cope today
    '"how do you"', '"how do i"', '"how are you"', '"what do you use"', '"what are you using"',
    '"how to deal with"', '"how do you keep track"', '"how do you manage"', '"how do you organize"',
    '"how do you handle"', '"how do you track"', '"your workflow"', '"your setup"',
    # frustration / gaps
    '"alternative to"', '"alternatives to"', '"replacement for"', '"why is there no"',
    '"why isn\'t there"', '"why are there no"', '"why is it so hard"', '"I wish"',
    '"wish existed"', '"frustrated"', '"annoying"', '"pain point"', '"painful"',
    '"tired of"', '"sick of"', '"still no"',
    # demand probes
    '"would you pay"', '"what would you pay for"', '"what problem"', '"problems you"',
    '"what do you wish"', '"what are you paying for"', '"worth paying for"',
    '"what sucks"', '"biggest pain"', '"unsolved"', '"idea"',
]


def fetch(params: dict) -> dict:
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=30) as resp:
                return json.loads(resp.read())
        except Exception as err:  # noqa: BLE001 - network errors are retried, then reported
            last = err
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"HN API failed for {params.get('query')}: {last}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--years", type=float, default=3.0, help="how far back to look")
    ap.add_argument("--min-points", type=int, default=2)
    ap.add_argument("--max-pages", type=int, default=5, help="pages of 100 per phrase")
    ap.add_argument("--phrase", action="append", default=[], help="extra phrase (repeatable)")
    ap.add_argument("--only-extra", action="store_true", help="use only the --phrase values")
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args()

    since = int(time.time() - args.years * 365 * 86400)
    phrases = (args.phrase if args.only_extra else PHRASES + args.phrase)
    posts: dict[str, dict] = {}

    for phrase in phrases:
        got = 0
        for page in range(args.max_pages):
            data = fetch({
                "query": phrase,
                "tags": "ask_hn",
                "hitsPerPage": 100,
                "page": page,
                "numericFilters": f"created_at_i>{since},points>={args.min_points}",
            })
            for hit in data.get("hits", []):
                post = posts.setdefault(hit["objectID"], {
                    "source": "hn",
                    "id": hit["objectID"],
                    "title": hit.get("title") or "",
                    "text": (hit.get("story_text") or "")[:1500],
                    "points": hit.get("points") or 0,
                    "comments": hit.get("num_comments") or 0,
                    "created": (hit.get("created_at") or "")[:10],
                    "url": f"https://news.ycombinator.com/item?id={hit['objectID']}",
                    "matched": [],
                })
                if phrase not in post["matched"]:
                    post["matched"].append(phrase)
                got += 1
            if page + 1 >= data.get("nbPages", 0):
                break
            time.sleep(0.2)
        print(f"  {phrase:32s} {got:4d} hits", flush=True)
        time.sleep(0.2)

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    ranked = sorted(posts.values(), key=lambda p: p["comments"] + p["points"], reverse=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        for post in ranked:
            fh.write(json.dumps(post, ensure_ascii=False) + "\n")
    print(f"done: {len(ranked)} unique threads -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
