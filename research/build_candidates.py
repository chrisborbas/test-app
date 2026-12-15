#!/usr/bin/env python3
"""Turn raw autocomplete suggestions into ranked lists of candidate problems.

Reads  research/data/raw/autocomplete.jsonl   (from mine_autocomplete.py)
Writes research/data/candidates.csv   one row per distinct need, scored
       research/data/families.csv     one row per seed pattern: how many different
                                      ways people finish "how much should i charge for ..."
       research/data/templates.csv    queries that repeat with different numbers
                                      ("how long to walk # miles"): one calculator, many searches
       research/data/snapshots/autocomplete-YYYY-MM-DD.txt.gz
                                      every suggestion kept in this run, so the next
                                      run can tell which ones are new
       research/data/summary.json     the totals for this run (report.html shows them)

What it does, in order:
  1. Flattens every suggestion and records which engines offered it, how high
     it ranked, and which seed patterns surfaced it. If a request was fetched
     more than once (a later --refresh run), only the latest answer counts.
  2. Drops noise: navigational/brand lookups, games, lyrics, adult, "near me".
  3. Groups wordings of the same need. "is there an app that tracks flight
     prices" and "website that tracks flight prices" both reduce to the key
     {flight, price, track} and become one candidate with two variants.
  4. Labels the shape of the solution each one implies (calculator, converter,
     generator, checker, tracker, ...). "content" means the honest answer is an
     article, not a tool.
  5. Scores each candidate. The score is a sorting aid, not a measurement:
       demand      = engines that suggest it + number of wordings + how highly
                     Google ranks it among its suggestions
       specificity = number of meaningful words (long tail = less competition)
       shape       = tool-shaped needs score above content-shaped ones
  6. Marks candidates that were absent from the previous snapshot. A query that
     has only just started being suggested is demand that has only just
     appeared, which is when the fewest people are competing for it.

None of this is search volume. Autocomplete tells you a query is common enough
to be suggested; it does not tell you whether that is 50 or 50,000 searches a
month. Validate a shortlist with a keyword tool before building.

Standard library only.
"""
from __future__ import annotations

import argparse
import collections
import csv
import gzip
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_IN = os.path.join(HERE, "data", "raw", "autocomplete.jsonl")
DEFAULT_OUT = os.path.join(HERE, "data", "candidates.csv")
OUT_FAMILIES = os.path.join(HERE, "data", "families.csv")
OUT_TEMPLATES = os.path.join(HERE, "data", "templates.csv")
OUT_SUMMARY = os.path.join(HERE, "data", "summary.json")
SNAPSHOTS = os.path.join(HERE, "data", "snapshots")
SNAPSHOT_PREFIX = "autocomplete-"
NUMBER = re.compile(r"\$?\d[\d,]*(?:\.\d+)?k?")

# Words that carry no information about the underlying need.
STOP = set("""
a an the and or but if of to in on at by for with from as into about over under between than then so
is are was were be been am do does did can could should would will may might must have has had
i me my mine you your yours we our us they them their it its this that these those there here
how what which who whom whose why when where
not no without out up down off very just only also too more most much many any some all each every
get got make made use using used need needs want wants know tell find help let lets way ways
app apps application website websites site sites tool tools program programs software online free best
good easy simple quick fast new one thing things someone anyone people person something
""".split())

# Suggestions containing these are almost never something a small tool can serve.
NOISE = re.compile(
    r"\b("
    r"gta|fortnite|minecraft|roblox|pokemon|pok[eé]mon|sims|elden ring|zelda|genshin|valorant|cod|warzone|palworld|"
    r"ps[45]|xbox|nintendo|steam deck|skyrim|stardew|fallout|bg3|baldur|diablo|wow|osrs|league of legends|"
    r"lyrics|song|songs|movie|movies|episode|season|netflix|anime|manga|tiktok trend|meme|"
    r"porn|sex|nude|onlyfans|xxx|escort|dating|hookup|"
    r"near me|login|log in|sign in|customer service|phone number|address|hours|coupon|promo code|"
    r"crossword|wordle|nyt|horoscope|zodiac|bible|quran|prayer|god|jesus|"
    r"pregnan\w*|period|symptoms?|cancer|diabetes|rash|pain|infection|std|hiv|"
    r"download(er)?|mp3|torrent|crack(ed)?|apk|mod|cheats?|hack|unblocked|"
    r"sbi|hdfc|icici|axis bank|lic|epf|pf|gst|emi|sip|ppf|nps|rupees?|lakh|crore"
    r")\b",
    re.I,
)

# Solution shapes, checked in order; first match wins.
SHAPES = [
    ("calculator", r"\b(calculat\w*|how much|how many|estimat\w*|cost of|what size|what percentage|formula|afford|worth it|break ?even|payoff|pay off|roi)\b|how long .*\d"),
    ("converter", r"\b(convert\w*|turn (a|an|my)|export|import|extract|merge|split|combine|compress|resize|transcrib\w*|translat\w*| to (pdf|excel|csv|json|text|word|mp4|jpg|png)\b)"),
    ("generator", r"\b(generat\w*|template|maker|builder|create a|make a|write a|write an|sample|example of|printable|letter|resume|invoice|contract|quote)\b"),
    ("checker", r"\b(check\w*|verify|validat\w*|test(er|ing)?|detect\w*|look ?up|find out|know if|tell if|identif\w*|scan\w*|analy[sz]\w*|legit|scam|safe)\b"),
    ("tracker", r"\b(track\w*|keep track|log|monitor\w*|remind\w*|notif\w*|schedul\w*|plan(ner|ning)?|organi[sz]\w*|manage|budget\w*|checklist|habit|journal)\b"),
    ("comparison", r"\b(compare\w*|comparison|vs|versus|better|cheaper|cheapest|alternative|which is|should i|is it worth|difference between)\b"),
    ("finder", r"\b(find|search\w*|shows?|lists?|rates?|reviews?|directory|database|map of|where (can|do|to))\b"),
    ("automation", r"\b(automat\w*|bulk|batch|sync|schedule|auto)\b"),
    ("eligibility", r"\b(eligible|qualify|do i need|do i have to|can i|am i|allowed|legal|required)\b"),
]
SHAPES = [(name, re.compile(rx, re.I)) for name, rx in SHAPES]
SHAPE_WEIGHT = {
    "calculator": 1.0, "converter": 0.9, "generator": 0.9, "checker": 0.9, "tracker": 0.85,
    "automation": 0.85, "comparison": 0.7, "finder": 0.7, "eligibility": 0.75, "content": 0.35,
}


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+(?:'[a-z]+)?", text.lower())


def stem(word: str) -> str:
    # Just enough to merge "tracks/tracking/tracker" and "prices/price".
    for suffix in ("ing", "ers", "er", "ies", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)] + ("y" if suffix == "ies" else "")
    return word


def need_key(text: str) -> tuple[str, ...]:
    return tuple(sorted({stem(t) for t in tokens(text) if t not in STOP and len(t) > 1}))


def shape_of(text: str) -> str:
    for name, rx in SHAPES:
        if rx.search(text):
            return name
    return "content"


def write_csv(path: str, rows: list[dict]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        if not rows:
            return
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--inp", default=DEFAULT_IN)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--min-words", type=int, default=4, help="drop suggestions shorter than this")
    ap.add_argument("--max-words", type=int, default=14)
    ap.add_argument("--top", type=int, default=10000, help="rows to keep in candidates.csv (0 = all)")
    ap.add_argument("--no-snapshot", action="store_true", help="do not write a dated snapshot of this run")
    args = ap.parse_args()

    # 1. flatten -----------------------------------------------------------
    latest: dict[tuple, dict] = {}
    with open(args.inp, encoding="utf-8") as fh:
        for line in fh:
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            latest[(rec["engine"], rec["q"], rec.get("cp"), rec.get("gl", "us"))] = rec
    run_date = max((rec.get("ts", "") for rec in latest.values()), default="")[:10]

    seen: dict[str, dict] = {}
    for rec in latest.values():
        rel = rec.get("relevance") or []
        for rank, suggestion in enumerate(rec.get("suggestions") or []):
            text = " ".join(suggestion.lower().split())
            entry = seen.setdefault(text, {
                "engines": set(), "groups": set(), "seeds": set(),
                "best_rank": 99, "relevance": 0, "hits": 0,
            })
            entry["engines"].add(rec["engine"])
            entry["groups"].add(rec.get("group", ""))
            entry["seeds"].add(rec.get("seed", ""))
            entry["best_rank"] = min(entry["best_rank"], rank)
            entry["hits"] += 1
            if rank < len(rel) and rec["engine"] == "google":
                entry["relevance"] = max(entry["relevance"], rel[rank])

    # 2. filter, 3. cluster ------------------------------------------------
    clusters: dict[tuple, list[tuple[str, dict]]] = collections.defaultdict(list)
    dropped: collections.Counter = collections.Counter()
    for text, entry in seen.items():
        words = text.split()
        if not text.isascii():
            dropped["non-ascii"] += 1
        elif len(words) < args.min_words or len(words) > args.max_words:
            dropped["too short or too long"] += 1
        elif NOISE.search(text):
            dropped["noise terms"] += 1
        else:
            key = need_key(text)
            if len(key) < 2:
                dropped["no content words"] += 1
            else:
                clusters[key].append((text, entry))
    kept = {text: entry for members in clusters.values() for text, entry in members}

    # previous snapshot, for "new since last run"
    previous: set[str] = set()
    previous_name = ""
    if os.path.isdir(SNAPSHOTS):
        older = sorted(
            f for f in os.listdir(SNAPSHOTS)
            if f.startswith(SNAPSHOT_PREFIX) and f.endswith(".txt.gz")
            and f[len(SNAPSHOT_PREFIX):len(SNAPSHOT_PREFIX) + 10] < run_date
        )
        if older:
            previous_name = older[-1]
            with gzip.open(os.path.join(SNAPSHOTS, previous_name), "rt", encoding="utf-8") as fh:
                previous = {line.rstrip("\n") for line in fh}

    # 4. label, 5. score, 6. mark new ---------------------------------------
    rows = []
    for key, members in clusters.items():
        # Representative = the wording most engines agree on, then the best ranked.
        members.sort(key=lambda m: (-len(m[1]["engines"]), -m[1]["relevance"], m[1]["best_rank"], len(m[0])))
        engines = set().union(*(m[1]["engines"] for m in members))
        groups = set().union(*(m[1]["groups"] for m in members))
        relevance = max(m[1]["relevance"] for m in members)
        hits = sum(m[1]["hits"] for m in members)
        shape = shape_of(" ".join(m[0] for m in members[:3]))

        demand = (
            1.5 * (len(engines) - 1)                       # 0..3: confirmed by independent engines
            + min(len(members), 6) * 0.5                   # 0.5..3: asked in several wordings
            + max(0.0, (relevance - 500) / 400.0)          # 0..~2: Google's own confidence
            + min(hits, 8) * 0.1
        )
        specificity = min(len(key), 6) / 6.0               # 0.33..1
        score = round(demand * (0.5 + 0.5 * specificity) * SHAPE_WEIGHT[shape], 2)

        rows.append({
            "score": score,
            "shape": shape,
            "query": members[0][0],
            "words": len(members[0][0].split()),
            "variants": len(members),
            "engines": "+".join(sorted(engines)),
            "google_relevance": relevance or "",
            "groups": "|".join(sorted(g for g in groups if g)),
            "new_since_last_run": ("yes" if not any(m[0] in previous for m in members) else "") if previous else "",
            "other_wordings": " ; ".join(m[0] for m in members[1:5]),
        })
    total_needs = len(rows)
    by_shape = collections.Counter(r["shape"] for r in rows)
    n_new = sum(1 for r in rows if r["new_since_last_run"])
    rows.sort(key=lambda r: -r["score"])
    write_csv(args.out, rows[: args.top] if args.top else rows)

    if not args.no_snapshot and run_date:
        os.makedirs(SNAPSHOTS, exist_ok=True)
        # mtime=0 keeps the file byte-identical when nothing changed
        snapshot = os.path.join(SNAPSHOTS, f"{SNAPSHOT_PREFIX}{run_date}.txt.gz")
        with open(snapshot, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=0) as gz:
            gz.write(("\n".join(sorted(kept)) + "\n").encode("utf-8"))

    # Families: for every seed pattern, the distinct things people put in the gap.
    families: dict[tuple, dict[str, tuple]] = {}
    for text, entry in kept.items():
        # (engines that suggest it, Google's relevance, rank): sorts strongest first
        strength = (len(entry["engines"]), entry["relevance"], -entry["best_rank"])
        for seed in entry["seeds"]:
            if "*" in seed:
                continue
            fixed = seed.lstrip("^").strip().lower()
            if seed.startswith("^"):
                if not text.endswith(" " + fixed):
                    continue
                filler = text[: -len(fixed)].strip()
            else:
                if not text.startswith(fixed + " "):
                    continue
                filler = text[len(fixed):].strip()
            if filler:
                fillers = families.setdefault((seed, "|".join(sorted(entry["groups"]))), {})
                fillers[filler] = max(fillers.get(filler, (0, 0, 0)), strength)
    merged: dict[str, dict] = {}
    for (seed, groups), fillers in families.items():
        slot = merged.setdefault(seed, {"groups": set(), "fillers": {}})
        slot["groups"].update(g for g in groups.split("|") if g)
        for filler, strength in fillers.items():
            slot["fillers"][filler] = max(slot["fillers"].get(filler, (0, 0, 0)), strength)
    family_rows = []
    for seed, slot in merged.items():
        fillers = slot["fillers"]
        fixed = seed.lstrip("^").strip()
        family_rows.append({
            "pattern": f"___ {fixed}" if seed.startswith("^") else f"{fixed} ___",
            "group": "|".join(sorted(slot["groups"])),
            "distinct_fill_ins": len(fillers),
            "confirmed_by_2plus_engines": sum(1 for v in fillers.values() if v[0] >= 2),
            "examples": " ; ".join(sorted(fillers, key=fillers.get, reverse=True)[:15]),
        })
    family_rows.sort(key=lambda r: -r["distinct_fill_ins"])
    write_csv(OUT_FAMILIES, family_rows)

    # Templates: the same sentence with different numbers in it. "how long will
    # it take to walk # miles" and "how long does it take to walk # miles" are
    # merged on their content words.
    templates: dict[tuple, dict] = {}
    for text, entry in kept.items():
        numbers = NUMBER.findall(text)
        if not numbers:
            continue
        key = need_key(NUMBER.sub(" numslot ", text))
        slot = templates.setdefault(key, {"values": set(), "engines": set(), "examples": [], "wordings": collections.Counter()})
        slot["values"].add(" / ".join(numbers))
        slot["engines"] |= entry["engines"]
        slot["wordings"][NUMBER.sub("#", text)] += 1
        if len(slot["examples"]) < 4:
            slot["examples"].append(text)
    template_rows = [
        {
            "template": slot["wordings"].most_common(1)[0][0],
            "distinct_values": len(slot["values"]),
            "engines": "+".join(sorted(slot["engines"])),
            "shape": shape_of(slot["examples"][0]),
            "examples": " ; ".join(slot["examples"]),
        }
        for slot in templates.values() if len(slot["values"]) >= 3
    ]
    template_rows.sort(key=lambda r: -r["distinct_values"])
    write_csv(OUT_TEMPLATES, template_rows)

    # Totals for this run; report.html reads them for its headline numbers.
    summary = {
        "run_date": run_date,
        "requests": len(latest),
        "unique_suggestions": len(seen),
        "kept_suggestions": len(kept),
        "distinct_needs": total_needs,
        "patterns": len(family_rows),
        "number_templates": len(template_rows),
        "long_questions": sum(
            1 for text, entry in kept.items() if len(text.split()) >= 9 and len(entry["engines"]) >= 2
        ),
        "candidates_listed": min(total_needs, args.top) if args.top else total_needs,
    }
    with open(OUT_SUMMARY, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
        fh.write("\n")

    print(f"{len(latest):,} requests ({run_date}) -> {len(seen):,} unique suggestions")
    for reason, n in dropped.most_common():
        print(f"  dropped {n:>7,}  {reason}")
    print(f"{len(kept):,} kept -> {total_needs:,} distinct needs")
    print("  by shape: " + ", ".join(f"{k} {v:,}" for k, v in by_shape.most_common()))
    if previous:
        print(f"  {n_new:,} needs are new since {previous_name}")
    print(f"wrote {min(total_needs, args.top) if args.top else total_needs:,} rows -> {args.out}")
    print(f"wrote {len(family_rows):,} families -> {OUT_FAMILIES}")
    print(f"wrote {len(template_rows):,} number templates -> {OUT_TEMPLATES}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
