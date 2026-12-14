#!/usr/bin/env python3
"""Boil the community miners' raw output down to short, readable lists.

Reads  research/data/raw/{hn,stackexchange,reddit}.jsonl
Writes research/data/hn_top.csv
       research/data/stackexchange_top.csv
       research/data/reddit_top.csv

Each list is ordered by its own evidence of shared pain:
  Hacker News     comments + points on threads that ask for a tool or a method
  Stack Exchange  views per year on questions nobody answered acceptably
  Reddit          comments on request-shaped posts, top 40 per subreddit

Standard library only.
"""
from __future__ import annotations

import csv
import json
import os
import re
import sys

from mine_reddit import REQUEST as REDDIT_REQUEST

VENTING = re.compile(r"\b(tired of|sick of)\b", re.I)

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "data", "raw")
OUT = os.path.join(HERE, "data")

# A thread counts as tool-seeking when its title asks for a thing or a method,
# not when it merely contains the word "how".
HN_ASK = re.compile(
    r"\b("
    r"(is|are) there (an?|any|some) .{0,60}?(tools?|apps?|services?|sites?|websites?|software|way|products?|platforms?|librar(y|ies)|extensions?|plugins?|alternatives?|solutions?)"
    r"|looking for (an?|some|any)?"
    r"|alternatives? to|replacement for"
    r"|what (do|did|are) you (all )?us(e|ing)"
    r"|how do you (track|manage|organi[sz]e|keep|handle|monitor|store|back ?up|automate|share|sync|document|take notes|plan|budget|deal with|find|get|test|remember|schedule|price|bill|invoice)"
    r"|why (is|are) there no|why isn't there|why aren't there"
    r"|recommend(ations?|ed)? (for|an?)|best (tools?|apps?|way|software|service|setup)"
    r"|(tool|app|service|software) (for|to|that)"
    r"|wish (there|existed)|would you pay"
    r")\b",
    re.I,
)
# Career / life-advice threads dominate Ask HN and are not product problems.
HN_SKIP = re.compile(
    r"\b(career|job|jobs|hired|hiring|interview|salary|laid off|layoff|burnout|depress\w*|anxiety|lonely|"
    r"meaning of life|co-?founder|who is hiring|freelancer\?|book|books|podcast|blog|blogs)\b",
    re.I,
)


def load(name: str) -> list[dict]:
    path = os.path.join(RAW, name)
    if not os.path.exists(path):
        print(f"  (skipping {name}: not mined yet)")
        return []
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def write(name: str, rows: list[dict], fields: list[str]) -> None:
    path = os.path.join(OUT, name)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    print(f"  wrote {len(rows):>4} rows -> {path}")


def main() -> int:
    # Hacker News
    hn = [p for p in load("hn.jsonl") if HN_ASK.search(p["title"]) and not HN_SKIP.search(p["title"])]
    for p in hn:
        p["engagement"] = p["comments"] + p["points"]
    hn.sort(key=lambda p: -p["engagement"])
    write("hn_top.csv", hn[:300], ["engagement", "comments", "points", "created", "title", "url"])

    # Stack Exchange: unanswered or unaccepted, still open, by views per year.
    se = [q for q in load("stackexchange.jsonl") if not q["accepted"] and not q["closed"]]
    se.sort(key=lambda q: -q["views_per_year"])
    per_site: dict[str, int] = {}
    top_se = []
    for q in se:
        if per_site.get(q["site"], 0) >= 150:
            continue
        per_site[q["site"]] = per_site.get(q["site"], 0) + 1
        q["tags"] = " ".join(q["tags"])
        top_se.append(q)
    write("stackexchange_top.csv", top_se,
          ["site", "views_per_year", "views", "answers", "score", "created", "title", "tags", "url"])

    # Reddit: the 40 most-discussed requests in each subreddit. Posts that only
    # matched on venting ("tired of ...") are dropped here; they are complaints,
    # not requests.
    reddit = [
        p for p in load("reddit.jsonl")
        if REDDIT_REQUEST.search(VENTING.sub(" ", p["title"]))
    ]
    reddit.sort(key=lambda p: -p["comments"])
    per_sub: dict[str, int] = {}
    top_reddit = []
    for p in reddit:
        if per_sub.get(p["subreddit"], 0) < 40:
            per_sub[p["subreddit"]] = per_sub.get(p["subreddit"], 0) + 1
            top_reddit.append(p)
    top_reddit.sort(key=lambda p: (p["subreddit"].lower(), -p["comments"]))
    write("reddit_top.csv", top_reddit, ["subreddit", "comments", "created", "title", "url"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
