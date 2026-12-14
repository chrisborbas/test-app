#!/usr/bin/env python3
"""Look at who actually ranks for a query, and say how beatable that looks.

For each query this fetches the first results page from DuckDuckGo's plain
HTML endpoint (its index is largely Bing's) and counts:

  dedicated   sites with a page about this exact need that looks like a tool
              or template for it, not an article that mentions it
  small       those of them that are calculator farms, free hosting, forums or
              marketplaces: pages with no authority behind them
  other       the rest (the script cannot tell a strong brand from a new
              niche site, so read the host names it lists)

and from that a verdict:

  open       nothing dedicated on the first page
  thin       one dedicated site, or only small ones
  contested  one or two other sites with a dedicated page
  crowded    three or more

"thin" is the common case in 2026: mass-produced calculator sites cover almost
every query. It means a better page can win, not that nobody has tried.

This is a first filter, not a ruling. It reads titles, not pages; it sees
DuckDuckGo, not Google; and DuckDuckGo throttles automated requests hard. From
a home connection expect roughly one query every few seconds. From a cloud
server expect most requests to be refused, which the script reports rather than
hides. Results are cached, so re-running continues where it stopped.

Usage:
    python3 research/check_serp.py --queries my_queries.txt
    python3 research/check_serp.py --from-candidates 100 --shapes calculator,tracker --min-words 6
    python3 research/check_serp.py --report-only          # rebuild the CSV from the cache

Reads/writes research/data/raw/serp.jsonl (cache, git-ignored)
Writes       research/data/serp_checks.csv

Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from build_candidates import STOP, stem, tokens

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "data", "raw", "serp.jsonl")
OUT = os.path.join(HERE, "data", "serp_checks.csv")
CANDIDATES = os.path.join(HERE, "data", "candidates.csv")
ENDPOINT = "https://html.duckduckgo.com/html/"
UA = "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"

# Words in a title or URL that mark a page as a thing you use, not an article.
TOOLISH = re.compile(
    r"calculat|\bcalc\b|generator|convert|checker|tracker|template|\btool|estimator|planner|builder|"
    r"\bmaker\b|\bquiz\b|finder|lookup|\bapp\b|software|spreadsheet|worksheet|\bform\b|printable|"
    r"sample letter|screener|comparison tool|simulator",
    re.I,
)
# Words that say what kind of thing the query wants; they should not count
# towards "is this page about the same subject".
GENERIC = {
    "calculator", "calculat", "calc", "generator", "generat", "convert", "converter", "checker", "check",
    "tracker", "track", "template", "tool", "estimator", "estimat", "planner", "plan", "builder", "maker",
    "app", "website", "software", "spreadsheet", "free", "online", "best", "sample", "example",
}
# Hosts with no particular authority: a dedicated page here is beatable.
SMALL_HOST = re.compile(
    r"calc|reddit\.com|quora\.com|stackexchange\.com|stackoverflow\.com|facebook\.com|youtube\.com|"
    r"pinterest\.|tiktok\.com|medium\.com|linkedin\.com|github\.io|pages\.dev|vercel\.app|netlify\.app|"
    r"onrender\.com|web\.app|blogspot\.|wordpress\.com|wixsite\.com|weebly\.com|sites\.google\.com|"
    r"softpedia\.com|sourceforge\.net|etsy\.com|payhip\.com|gumroad\.com|apps\.apple\.com|"
    r"play\.google\.com|chromewebstore\.google\.com|forum|community\.",
    re.I,
)


# Different words people and page titles use for the same thing.
SAME = {
    "charg": "price", "pric": "price", "cost": "price", "rate": "price", "fee": "price", "cheap": "price",
    "house": "home", "rental": "rent", "renting": "rent", "automobile": "car", "vehicle": "car",
    "letter": "letter", "form": "letter", "budget": "budget", "sav": "budget",
}
# Question scaffolding that says nothing about the subject.
FILLER = {"much", "many", "long", "easy", "eligible", "qualify", "keep", "track", "notified", "figure"}


def content_stems(text: str) -> set[str]:
    stems = set()
    for tok in tokens(text):
        if tok in STOP or tok in FILLER or len(tok) < 2:
            continue
        word = stem(tok)
        word = SAME.get(word, SAME.get(tok, word))
        if word not in GENERIC:
            stems.add(word)
    return stems


def fetch(query: str) -> tuple[str, list[dict]]:
    """Returns (status, results). status is 'ok', 'refused' or 'error'."""
    url = ENDPOINT + "?" + urllib.parse.urlencode({"q": query, "kl": "us-en"})
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            if resp.status != 200:  # 202 is DuckDuckGo's "too many requests" page
                return "refused", []
            body = resp.read()
            if resp.headers.get("Content-Encoding") == "gzip":
                body = gzip.decompress(body)
    except (urllib.error.URLError, TimeoutError, OSError):
        return "error", []
    page = body.decode("utf-8", "replace")
    results = []
    pattern = r'<a[^>]*class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>(.*?)(?=<a[^>]*class="result__a"|$)'
    for match in re.finditer(pattern, page, re.S):
        href = html.unescape(match.group(1))
        target = urllib.parse.parse_qs(urllib.parse.urlparse(href).query).get("uddg", [href])[0]
        if "duckduckgo.com/y.js" in target:  # advertisement
            continue
        snippet = re.search(r'class="result__snippet"[^>]*>(.*?)</a>', match.group(3), re.S)
        results.append({
            "url": target,
            "host": urllib.parse.urlparse(target).netloc.lower().removeprefix("www."),
            "title": html.unescape(re.sub(r"<[^>]+>", "", match.group(2))).strip(),
            "snippet": html.unescape(re.sub(r"<[^>]+>", "", snippet.group(1))).strip() if snippet else "",
        })
    return ("ok" if results else "refused"), results


def judge(query: str, results: list[dict]) -> dict:
    wanted = content_stems(query)
    need = len(wanted) if len(wanted) <= 2 else max(2, (len(wanted) + 1) // 2)
    dedicated: dict[str, bool] = {}
    for res in results[:10]:
        text = f"{res['title']} {urllib.parse.unquote(urllib.parse.urlparse(res['url']).path)}"
        if len(wanted & content_stems(text)) >= need and TOOLISH.search(text):
            dedicated[res["host"]] = bool(SMALL_HOST.search(res["host"]))
    small = sum(dedicated.values())
    other = len(dedicated) - small
    if not dedicated:
        verdict = "open"
    elif other == 0 or len(dedicated) == 1:
        verdict = "thin"
    elif other <= 2:
        verdict = "contested"
    else:
        verdict = "crowded"
    return {
        "query": query,
        "verdict": verdict,
        "dedicated_sites": len(dedicated),
        "of_which_small": small,
        "dedicated_hosts": " ".join(dedicated),
        "first_page_hosts": " ".join(dict.fromkeys(r["host"] for r in results[:10])),
        "top_titles": " | ".join(r["title"][:70] for r in results[:5]),
    }


def load_cache() -> dict[str, dict]:
    cache: dict[str, dict] = {}
    if os.path.exists(CACHE):
        with open(CACHE, encoding="utf-8") as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                cache[rec["query"]] = rec
    return cache


def queries_from_candidates(n: int, shapes: set[str], min_words: int) -> list[str]:
    picked = []
    with open(CANDIDATES, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if shapes and row["shape"] not in shapes:
                continue
            if int(row["words"]) < min_words or "+" not in row["engines"]:
                continue
            picked.append(row["query"])
            if len(picked) >= n:
                break
    return picked


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--queries", help="text file, one query per line")
    ap.add_argument("--from-candidates", type=int, default=0, metavar="N", help="take the top N rows of candidates.csv that pass the filters")
    ap.add_argument("--shapes", default="", help="with --from-candidates: comma-separated shapes to keep")
    ap.add_argument("--min-words", type=int, default=5, help="with --from-candidates: minimum words in the query")
    ap.add_argument("--pause", type=float, default=6.0, help="seconds between requests")
    ap.add_argument("--backoff", type=float, default=120.0, help="seconds to wait after a refused request")
    ap.add_argument("--max-refusals", type=int, default=12, help="give up after this many refusals in a row")
    ap.add_argument("--report-only", action="store_true", help="fetch nothing; rebuild the CSV from the cache")
    args = ap.parse_args()

    queries: list[str] = []
    if args.queries:
        with open(args.queries, encoding="utf-8") as fh:
            queries += [line.strip().lower() for line in fh if line.strip() and not line.startswith("#")]
    if args.from_candidates:
        queries += queries_from_candidates(args.from_candidates, {s for s in args.shapes.split(",") if s}, args.min_words)
    queries = list(dict.fromkeys(queries))
    if not queries and not args.report_only:
        ap.error("give --queries, --from-candidates or --report-only")

    cache = load_cache()
    todo = [q for q in queries if q not in cache]
    fetched = refused_run = refused_total = 0
    if todo and not args.report_only:
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        with open(CACHE, "a", encoding="utf-8") as out:
            i = 0
            while i < len(todo):
                status, results = fetch(todo[i])
                if status == "ok":
                    rec = {"query": todo[i], "engine": "duckduckgo", "results": results,
                           "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
                    out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    out.flush()
                    cache[todo[i]] = rec
                    fetched += 1
                    refused_run = 0
                    i += 1
                    time.sleep(args.pause)
                else:
                    refused_run += 1
                    refused_total += 1
                    if refused_run >= args.max_refusals:
                        print(f"  stopping: {refused_run} requests refused in a row", flush=True)
                        break
                    print(f"  refused ({status}) on {todo[i]!r}; waiting {args.backoff:.0f}s", flush=True)
                    time.sleep(args.backoff)
                if fetched and fetched % 10 == 0 and status == "ok":
                    print(f"  {fetched}/{len(todo)} fetched", flush=True)

    rows = [judge(q, rec["results"]) for q, rec in cache.items()]
    order = {"open": 0, "thin": 1, "contested": 2, "crowded": 3}
    rows.sort(key=lambda r: (order[r["verdict"]], r["dedicated_sites"], r["query"]))
    counts = {v: sum(1 for r in rows if r["verdict"] == v) for v in order}
    print(f"fetched {fetched} this run ({refused_total} refusals); {len(rows)} queries judged: "
          + ", ".join(f"{k} {v}" for k, v in counts.items()))
    if not rows:
        print("nothing to report: no results in the cache yet")
        return 1 if todo else 0
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
