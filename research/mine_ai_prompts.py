#!/usr/bin/env python3
"""Sample what people actually type into an AI chatbot.

Nobody publishes ChatGPT's or Claude's query logs, but the Allen Institute's
WildChat dataset comes close: 3.2 million real conversations with GPT models,
collected (with consent) from a free public chat interface between April 2023
and July 2025, released under the ODC-BY licence.
  https://huggingface.co/datasets/allenai/WildChat-4.8M

This script downloads some of its shards and extracts the opening message of
each English conversation - the thing the person came to get done.

Three filters matter, because the raw logs are not all people typing questions:
  * length: by 2025 most traffic is scripts pasting 30,000-character prompts,
    so only openings between --min-chars and --max-chars are kept;
  * per-user cap: one heavy user (identified by the dataset's hashed IP)
    cannot contribute more than --per-user-cap prompts;
  * near-duplicates: prompts sharing the same first 60 characters are counted
    once (templated/automated use).

Who this sample is: people using a free GPT front-end - more developers,
students, writers and non-US users than the general public. Treat it as a view
into what people hand to an AI, not as market-size data.

Usage:
    python3 research/mine_ai_prompts.py                    # default: 20 shards spread over 2023-2025 (~5 GB)
    python3 research/mine_ai_prompts.py --shards 80-85     # most recent only

Output: research/data/raw/ai_prompts.jsonl (rewritten on each run). This file
contains other people's messages: it is git-ignored on purpose, do not publish it.

Needs:  pip install pyarrow
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import shutil
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.join(HERE, "data", "raw", "ai_prompts.jsonl")
DEFAULT_CACHE = os.path.join(HERE, "data", "cache", "wildchat")
SHARD_URL = "https://huggingface.co/datasets/allenai/WildChat-4.8M/resolve/main/data/train-{i:05d}-of-00086.parquet"
COLUMNS = ["conversation", "language", "timestamp", "country", "model", "turn", "hashed_ip"]


def parse_shards(spec: str) -> list[int]:
    out: list[int] = []
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            lo, hi = part.split("-", 1)
            out.extend(range(int(lo), int(hi) + 1))
        elif part:
            out.append(int(part))
    return out


def download(i: int, cache: str) -> str:
    os.makedirs(cache, exist_ok=True)
    path = os.path.join(cache, f"train-{i:05d}.parquet")
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return path
    url = SHARD_URL.format(i=i)
    print(f"  downloading shard {i}", flush=True)
    tmp = path + ".part"
    with urllib.request.urlopen(url, timeout=120) as resp, open(tmp, "wb") as fh:
        shutil.copyfileobj(resp, fh, length=1 << 20)
    os.replace(tmp, path)
    return path


WRAPPED = re.compile(r"^(?:(?:System|Assistant):.*?)?User:\s*(.+?)\s*(?:User:|Assistant:|System:|$)", re.S)


def unwrap(text: str) -> tuple[str, bool]:
    """Some traffic comes from other people's apps, which send the whole chat
    as one "User: ... Assistant:" transcript. Returns (the user's own words,
    whether the message was wrapped like that)."""
    if text.startswith(("User:", "System:", "Assistant:")):
        match = WRAPPED.match(text)
        if match:
            return match.group(1).strip(), True
    return text, False


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--shards", default="14,18,22,26,30,36,42,48,54,60,66,72,76,78,80-85", help="shard numbers 0-85, e.g. '40-45,80-85' (later = more recent)")
    ap.add_argument("--language", default="English")
    ap.add_argument("--min-chars", type=int, default=15)
    ap.add_argument("--max-chars", type=int, default=600)
    ap.add_argument("--per-user-cap", type=int, default=15)
    ap.add_argument("--cache", default=DEFAULT_CACHE)
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args()

    try:
        import pyarrow.parquet as pq
    except ImportError:
        sys.exit("This script needs pyarrow:  pip install pyarrow")

    per_user: collections.Counter = collections.Counter()
    seen_openings: set[str] = set()
    stats: collections.Counter = collections.Counter()
    first_ts = last_ts = None

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as out:
        for i in parse_shards(args.shards):
            path = download(i, args.cache)
            for batch in pq.ParquetFile(path).iter_batches(batch_size=1000, columns=COLUMNS):
                for row in batch.to_pylist():
                    stats["conversations"] += 1
                    convo = row["conversation"] or []
                    if row["language"] != args.language or not convo or convo[0].get("role") != "user":
                        stats["skipped: other language / no user turn"] += 1
                        continue
                    text, via_app = unwrap(" ".join((convo[0].get("content") or "").split()))
                    if len(text) > args.max_chars:
                        stats["skipped: too long (pasted / automated)"] += 1
                        continue
                    if len(text) < args.min_chars:
                        stats["skipped: too short"] += 1
                        continue
                    opening = text[:60].lower()
                    if opening in seen_openings:
                        stats["skipped: duplicate opening"] += 1
                        continue
                    user = row.get("hashed_ip") or ""
                    if per_user[user] >= args.per_user_cap:
                        stats["skipped: per-user cap"] += 1
                        continue
                    seen_openings.add(opening)
                    per_user[user] += 1
                    ts = row["timestamp"].strftime("%Y-%m-%d") if row["timestamp"] else ""
                    first_ts = min(first_ts or ts, ts)
                    last_ts = max(last_ts or ts, ts)
                    out.write(json.dumps({
                        "source": "wildchat",
                        "date": ts,
                        "country": row.get("country") or "",
                        "model": row.get("model") or "",
                        "turns": row.get("turn") or 0,
                        "user": user[:10],
                        "via_app": via_app,
                        "text": text,
                    }, ensure_ascii=False) + "\n")
                    stats["kept"] += 1
            print(f"  shard {i}: {stats['kept']} prompts kept so far", flush=True)

    for key, n in stats.most_common():
        print(f"  {n:>9,}  {key}")
    print(f"done: {stats['kept']:,} prompts from {len(per_user):,} users, {first_ts} to {last_ts} -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
