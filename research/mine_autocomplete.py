#!/usr/bin/env python3
"""Mine search-engine autocomplete for the questions people actually type.

Autocomplete suggestions are built from real query logs, so a suggestion is
evidence that enough people typed that exact thing for the engine to offer it.
This script walks a list of "problem-shaped" seed patterns (see seeds.txt) and
records everything the engines suggest.

Usage:
    python3 research/mine_autocomplete.py                  # all seeds, Google + Bing
    python3 research/mine_autocomplete.py --groups calculate,decide
    python3 research/mine_autocomplete.py --seed "how to plan a wedding" --depth 2
    python3 research/mine_autocomplete.py --engines google,bing,ddg,youtube --gl gb

Output is appended to research/data/raw/autocomplete.jsonl, one line per
request. Requests already in that file are skipped, so the script is safe to
stop and re-run, and a re-run months later only fetches what is new when you
pass --refresh (each line carries a timestamp, which is what makes
"what appeared since last time" diffs possible).

Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import string
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SEEDS = os.path.join(HERE, "seeds.txt")
DEFAULT_OUT = os.path.join(HERE, "data", "raw", "autocomplete.jsonl")

BROWSER_UA = "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"
# Bing's OpenSearch endpoint answers 204 (empty) to browser user agents and
# 200 to plain ones, so it gets its own.
PLAIN_UA = "Mozilla/5.0 (compatible; autocomplete-research)"


# --------------------------------------------------------------------------
# Engines. Each returns (suggestions, relevance-or-None) for one query.
# --------------------------------------------------------------------------

def _get(url: str, ua: str, timeout: float = 20.0) -> str:
    req = urllib.request.Request(
        url, headers={"User-Agent": ua, "Accept-Language": "en-US,en;q=0.9"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        charset = resp.headers.get_content_charset() or "utf-8"
    return raw.decode(charset, "replace")


def google(q: str, cp: int | None, gl: str, hl: str, ds: str = ""):
    params = {"client": "chrome", "hl": hl, "gl": gl, "q": q}
    if cp is not None:
        params["cp"] = str(cp)
    if ds:
        params["ds"] = ds
    body = _get(
        "https://www.google.com/complete/search?" + urllib.parse.urlencode(params),
        BROWSER_UA,
    )
    data = json.loads(body)
    suggestions = data[1]
    meta = data[4] if len(data) > 4 and isinstance(data[4], dict) else {}
    relevance = meta.get("google:suggestrelevance")
    types = meta.get("google:suggesttype") or []
    # Keep plain query suggestions only (drop NAVIGATION / ENTITY rows).
    keep = [i for i in range(len(suggestions)) if i >= len(types) or types[i] == "QUERY"]
    suggestions = [suggestions[i] for i in keep]
    if relevance:
        relevance = [relevance[i] for i in keep if i < len(relevance)]
    return suggestions, relevance


def youtube(q: str, cp: int | None, gl: str, hl: str):
    return google(q, cp, gl, hl, ds="yt")


def bing(q: str, cp: int | None, gl: str, hl: str):
    body = _get(
        "https://api.bing.com/osjson.aspx?" + urllib.parse.urlencode({"query": q}),
        PLAIN_UA,
    )
    if not body.strip():
        return [], None
    return json.loads(body)[1], None


def ddg(q: str, cp: int | None, gl: str, hl: str):
    body = _get(
        "https://duckduckgo.com/ac/?" + urllib.parse.urlencode({"q": q, "type": "list"}),
        BROWSER_UA,
    )
    return json.loads(body)[1], None


ENGINES = {"google": google, "bing": bing, "ddg": ddg, "youtube": youtube}
# Only Google honours the cursor-position parameter that suffix patterns need.
SUFFIX_ENGINES = {"google", "youtube"}


class RateLimiter:
    """Spaces requests to one engine at least `interval` seconds apart."""

    def __init__(self, interval: float):
        self.interval = interval
        self.lock = threading.Lock()
        self.next_at = 0.0

    def wait(self):
        with self.lock:
            now = time.monotonic()
            start = max(now, self.next_at)
            self.next_at = start + self.interval
        delay = start - now
        if delay > 0:
            time.sleep(delay)


# --------------------------------------------------------------------------
# Seeds -> request plan
# --------------------------------------------------------------------------

def load_seeds(path: str) -> list[tuple[str, str]]:
    """Returns [(group, pattern)]."""
    seeds, group = [], "ungrouped"
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("[") and line.endswith("]"):
                group = line[1:-1].strip()
                continue
            seeds.append((group, line))
    return seeds


def plan_for_seed(pattern: str, letters: str) -> list[tuple[str, int | None, str]]:
    """Expands one pattern into [(query, cursor_pos, kind)]."""
    if pattern.startswith("^"):
        tail = pattern[1:].strip()
        # Cursor at 0 asks "what usually comes before this?"; a letter with the
        # cursor after it asks the same restricted to that first letter.
        plan = [(" " + tail, 0, "suffix")]
        plan += [(f"{c} {tail}", 1, "suffix") for c in letters]
        return plan
    if "*" in pattern:
        return [(pattern, None, "wildcard")]
    plan = [(pattern, None, "prefix"), (pattern + " ", None, "prefix")]
    plan += [(f"{pattern} {c}", None, "prefix") for c in letters]
    return plan


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--seeds", default=DEFAULT_SEEDS, help="seed file (default: seeds.txt)")
    ap.add_argument("--seed", action="append", default=[], help="ad-hoc seed pattern (repeatable); skips the seed file")
    ap.add_argument("--groups", default="", help="comma-separated seed groups to run (default: all)")
    ap.add_argument("--engines", default="google,bing", help="comma-separated: google,bing,ddg,youtube")
    ap.add_argument("--depth", type=int, default=1, help="2 = also expand each first-level suggestion one step further")
    ap.add_argument("--depth2-cap", type=int, default=25, help="max suggestions per seed to expand at depth 2")
    ap.add_argument("--letters", default=string.ascii_lowercase, help="characters for alphabet soup")
    ap.add_argument("--gl", default="us", help="country code for Google (default: us)")
    ap.add_argument("--hl", default="en", help="language code for Google (default: en)")
    ap.add_argument("--rps", type=float, default=4.0, help="max requests per second, per engine")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--refresh", action="store_true", help="re-fetch requests that are already in the output file")
    args = ap.parse_args()

    engines = [e.strip() for e in args.engines.split(",") if e.strip()]
    unknown = [e for e in engines if e not in ENGINES]
    if unknown:
        ap.error(f"unknown engine(s): {', '.join(unknown)}")

    if args.seed:
        seeds = [("adhoc", s) for s in args.seed]
    else:
        seeds = load_seeds(args.seeds)
        if args.groups:
            wanted = {g.strip() for g in args.groups.split(",")}
            seeds = [s for s in seeds if s[0] in wanted]
    if not seeds:
        ap.error("no seeds selected")

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    # Requests already on disk: skipped, but kept in memory so a depth-2 run
    # can build on a depth-1 run made earlier.
    done: dict[tuple, dict] = {}
    if os.path.exists(args.out) and not args.refresh:
        with open(args.out, encoding="utf-8") as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                done[(rec["engine"], rec["q"], rec.get("cp"), rec.get("gl", "us"))] = rec

    limiters = {e: RateLimiter(1.0 / args.rps) for e in engines}
    write_lock = threading.Lock()
    out_fh = open(args.out, "a", encoding="utf-8")
    stats = {"requests": 0, "skipped": 0, "errors": 0, "suggestions": 0}

    def fetch(engine: str, q: str, cp: int | None, group: str, seed: str, kind: str, depth: int):
        key = (engine, q, cp, args.gl)
        if key in done:
            stats["skipped"] += 1
            return done[key]
        last_err = None
        for attempt in range(4):
            limiters[engine].wait()
            try:
                suggestions, relevance = ENGINES[engine](q, cp, args.gl, args.hl)
                break
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError, IndexError) as err:
                last_err = err
                time.sleep(2.0 * (attempt + 1) ** 2)
        else:
            stats["errors"] += 1
            print(f"  ! {engine} {q!r}: {last_err}", file=sys.stderr)
            return None
        rec = {
            "engine": engine, "q": q, "cp": cp, "gl": args.gl,
            "group": group, "seed": seed, "kind": kind, "depth": depth,
            "suggestions": suggestions, "relevance": relevance,
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        with write_lock:
            out_fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            out_fh.flush()
            done[key] = rec
            stats["requests"] += 1
            stats["suggestions"] += len(suggestions)
        return rec

    def run_batch(jobs: list[tuple]) -> list[dict]:
        # The same query can come from two seeds; fetch it once.
        seen, unique = set(), []
        for job in jobs:
            if job[:3] not in seen:
                seen.add(job[:3])
                unique.append(job)
        jobs = unique
        results = []
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = [pool.submit(fetch, *job) for job in jobs]
            for i, fut in enumerate(as_completed(futures), 1):
                rec = fut.result()
                if rec:
                    results.append(rec)
                if i % 500 == 0:
                    print(f"  {i}/{len(jobs)} requests  ({stats['suggestions']} suggestions, {stats['errors']} errors)", flush=True)
        return results

    # Depth 1
    jobs = []
    for group, pattern in seeds:
        for q, cp, kind in plan_for_seed(pattern, args.letters):
            for engine in engines:
                if kind == "suffix" and engine not in SUFFIX_ENGINES:
                    continue
                if kind == "wildcard" and engine not in SUFFIX_ENGINES:
                    continue
                jobs.append((engine, q, cp, group, pattern, kind, 1))
    print(f"depth 1: {len(seeds)} seeds -> {len(jobs)} requests across {', '.join(engines)}", flush=True)
    first = run_batch(jobs)

    # Depth 2: take the strongest first-level suggestions for each seed and ask
    # the engine to keep completing them. This is where the long tail lives.
    if args.depth >= 2:
        per_seed: dict[tuple, dict[str, int]] = {}
        for rec in first:
            if rec["kind"] != "prefix":
                continue
            bucket = per_seed.setdefault((rec["group"], rec["seed"]), {})
            rel = rec["relevance"] or []
            for i, s in enumerate(rec["suggestions"]):
                score = rel[i] if i < len(rel) else 500 - i
                if s.lower().startswith(rec["seed"].lower()) and len(s.split()) <= 9:
                    bucket[s] = max(bucket.get(s, 0), score)
        jobs = []
        for (group, pattern), bucket in per_seed.items():
            top = sorted(bucket, key=bucket.get, reverse=True)[: args.depth2_cap]
            for s in top:
                for engine in engines:
                    jobs.append((engine, s + " ", None, group, pattern, "prefix", 2))
        print(f"depth 2: {len(jobs)} requests", flush=True)
        run_batch(jobs)

    out_fh.close()
    print(
        f"done: {stats['requests']} new requests, {stats['skipped']} already cached, "
        f"{stats['errors']} errors, {stats['suggestions']} suggestions -> {args.out}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
