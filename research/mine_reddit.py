#!/usr/bin/env python3
"""Mine Reddit for posts where someone asks for a tool, or describes a
recurring chore they have no good way to do.

Reddit blocks unauthenticated requests from cloud servers, so this reads the
public Arctic Shift archive (https://arctic-shift.photon-reddit.com) instead.
It walks each subreddit backwards in time and keeps the posts whose title
looks like a request ("is there an app that...", "how do you keep track
of...", "looking for software to...").

Notes on the data:
  * Archived `score` is captured soon after posting and is usually stale;
    `num_comments` is refreshed and is the better engagement signal.
  * Full-text search on the archive is unreliable (it times out), which is
    why this pages through listings and filters locally.

Usage:
    python3 research/mine_reddit.py                       # default subreddits, 120 days
    python3 research/mine_reddit.py --subs excel,googlesheets --days 30
    python3 research/mine_reddit.py --subs Teachers --keep-all

Output: research/data/raw/reddit.jsonl (appended; already-seen posts are skipped).

Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.join(HERE, "data", "raw", "reddit.jsonl")
API = "https://arctic-shift.photon-reddit.com/api/posts/search"
UA = "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"
FIELDS = "id,title,selftext,num_comments,score,created_utc,subreddit,link_flair_text"

# Subreddits where people ask for things rather than announce them.
DEFAULT_SUBS = [
    # explicit requests / ideas
    "SomebodyMakeThis", "AppIdeas", "Lightbulb", "software", "androidapps",
    # spreadsheets are prototype apps: each "how do I make Excel do X" is a spec
    "excel", "googlesheets",
    # people running something small and coping with manual work
    "smallbusiness", "freelance", "EtsySellers", "Landlord", "Bookkeeping",
    # everyday life admin
    "productivity", "Teachers", "personalfinance",
]

REQUEST = re.compile(
    r"\b("
    r"is there (an?|any) (\w+ ){0,3}(app|tool|website|site|software|program|service|extension|plugin|way|template|spreadsheet|calculator|formula)"
    r"|are there any (\w+ ){0,3}(apps?|tools?|websites?|sites?|software|programs?|services?|extensions?)"
    r"|(looking|searching) for (an?|some|any|the best|a good)? ?(\w+ ){0,3}(app|tool|website|site|software|program|service|extension|template|spreadsheet|tracker|calculator|solution|way)"
    r"|(app|tool|website|software|program|extension|spreadsheet|template) (that|which|to|for) "
    r"|need (an?|some) (\w+ ){0,3}(app|tool|software|program|template|spreadsheet|tracker|calculator|way|solution)"
    r"|how (do|does|can|would|should) (you|i|we|one|everyone|people) (\w+ ){0,2}(track|keep track|manage|organi[sz]e|handle|automate|calculate|deal with|schedule|plan|budget|price|invoice|remember|store|monitor|split|convert|compare)"
    r"|what (do|are) you (all |guys )?us(e|ing) (for|to)"
    r"|(i )?wish there (was|were)|why is(n't| not) there|why is there no|does (anyone|anybody) know (of )?an?"
    r"|somebody (should )?make|someone (should|please) (make|build)|\[request\]"
    r"|alternative to|replacement for|tired of|sick of"
    r"|automat(e|ically|ion)|keep(ing)? track of"
    r")",
    re.I,
)
# Posts announcing the author's own product are noise for this purpose.
PROMO = re.compile(
    r"\b(i (made|built|created|launched|developed|am building|just built|wrote|forked)|i'm building|we (built|made|launched)"
    r"|(made|built|wrote|forked|created|building) (a|an|this|my)\b|so i (built|made|wrote|forked)"
    r"|my (new )?(app|tool|startup|saas|extension)|introducing|showcase|feedback on my|roast my|launch(ed|ing)|beta testers?"
    r"|open[- ]?source|github|v?\d+\.\d+\.\d+|free, |would you (use|pay)|validate my)\b",
    re.I,
)


def fetch(params: dict) -> list[dict]:
    url = API + "?" + urllib.parse.urlencode(params)
    last = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as resp:
                payload = json.loads(resp.read())
            if payload.get("error"):
                raise RuntimeError(payload["error"])
            return payload.get("data") or []
        except urllib.error.HTTPError as err:
            last = f"HTTP {err.code} {err.read().decode('utf-8', 'replace')[:120]}"
        except Exception as err:  # noqa: BLE001 - retried, then reported
            last = str(err)
        time.sleep(4 * (attempt + 1))
    raise RuntimeError(last)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--subs", default=",".join(DEFAULT_SUBS), help="comma-separated subreddit names")
    ap.add_argument("--days", type=int, default=120, help="how far back to walk each subreddit")
    ap.add_argument("--max-pages", type=int, default=120, help="safety cap per subreddit (100 posts per page)")
    ap.add_argument("--keep-all", action="store_true", help="keep every post, not just request-shaped ones")
    ap.add_argument("--pause", type=float, default=1.2, help="seconds between requests")
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args()

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    seen: set[str] = set()
    if os.path.exists(args.out):
        with open(args.out, encoding="utf-8") as fh:
            for line in fh:
                try:
                    seen.add(json.loads(line)["id"])
                except (json.JSONDecodeError, KeyError):
                    continue

    now = int(time.time())
    oldest_wanted = now - args.days * 86400
    total_kept = 0
    with open(args.out, "a", encoding="utf-8") as out:
        for sub in [s.strip() for s in args.subs.split(",") if s.strip()]:
            before, scanned, kept = now, 0, 0
            for _ in range(args.max_pages):
                try:
                    posts = fetch({
                        "subreddit": sub, "limit": 100, "sort": "desc",
                        "after": oldest_wanted, "before": before, "fields": FIELDS,
                    })
                except RuntimeError as err:
                    print(f"  ! r/{sub}: {err}", file=sys.stderr)
                    break
                if not posts:
                    break
                for post in posts:
                    scanned += 1
                    title = post.get("title") or ""
                    body = post.get("selftext") or ""
                    if body in ("[removed]", "[deleted]"):
                        body = ""
                    if post["id"] in seen:
                        continue
                    if not args.keep_all and (not REQUEST.search(title) or PROMO.search(title)):
                        continue
                    seen.add(post["id"])
                    out.write(json.dumps({
                        "source": "reddit",
                        "subreddit": post.get("subreddit") or sub,
                        "id": post["id"],
                        "title": title,
                        "text": body[:800],
                        "comments": post.get("num_comments") or 0,
                        "score": post.get("score") or 0,
                        "flair": post.get("link_flair_text") or "",
                        "created": time.strftime("%Y-%m-%d", time.gmtime(post["created_utc"])),
                        "url": f"https://www.reddit.com/r/{post.get('subreddit') or sub}/comments/{post['id']}/",
                    }, ensure_ascii=False) + "\n")
                    kept += 1
                out.flush()
                before = min(p["created_utc"] for p in posts)
                if len(posts) < 100:
                    break
                time.sleep(args.pause)
            total_kept += kept
            span = (now - before) // 86400
            print(f"  r/{sub}: scanned {scanned} posts over ~{span} days, kept {kept}", flush=True)
    print(f"done: {total_kept} new request-shaped posts -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
