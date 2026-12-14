#!/usr/bin/env python3
"""Summarise what people hand to an AI chatbot, without republishing their words.

Reads  research/data/raw/ai_prompts.jsonl   (from mine_ai_prompts.py)
Writes research/data/ai_jobs.csv        share of prompts per "job to be done"
       research/data/ai_openings.csv    the most repeated ways a prompt starts

Why the openings matter: when hundreds of different people start a prompt with
the same words ("translate the following text to", "respond to this message
in"), that is a job people do over and over through a general chat box - which
is exactly what a single-purpose tool can do better.

Only aggregate counts are written. An opening is listed only when at least
--min-users different people used it, so nothing personal ends up in the CSVs.

Standard library only.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_IN = os.path.join(HERE, "data", "raw", "ai_prompts.jsonl")
OUT_JOBS = os.path.join(HERE, "data", "ai_jobs.csv")
OUT_OPENINGS = os.path.join(HERE, "data", "ai_openings.csv")

LANGS = r"(english|spanish|french|german|japanese|chinese|arabic|korean|italian|portuguese|russian|hindi|indonesian|turkish|dutch|polish|latin)"

# The job someone is handing over. Checked in order; the first match wins, so
# this is a rough sort, good to within a few percentage points, not a census.
JOBS = [
    ("translate", rf"\b(translat\w*|traduc\w*|how (do you|to|do i) say|(in|into|to) {LANGS})\b"),
    ("write my reply", r"\b(respond to|reply to|answer (to )?(this|the|my) (e-?mail|message|comment|text)|write (a|an|my) (reply|response))\b"),
    ("fix or rewrite my text", r"\b(correct (this|the|my|for)|grammar|re-?write|rephras\w*|paraphras\w*|proof-?read\w*|refin\w*|polish|better (sentence|way to say)|improve (this|my|the)|make (it|this) (sound|more|shorter|better)|shorten|humani[sz]e|reword|enhance:?)\b"),
    ("summarise or explain a text", r"\b(summar\w*|explain the following|explain this|key points|tl;?dr|what does this (mean|say))\b"),
    ("code and technical", r"\b(code|coding|python|javascript|typescript|java|c\+\+|c#|html|css|sql|regex|function|error|traceback|exception|api|linux|ubuntu|docker|git|github|bash|script|unity|arduino|react|node|json|compile|debug|server)\b"),
    ("spreadsheet formulas", r"\b(excel|google sheets?|spreadsheet|vlookup|formula|vba|pivot)\b"),
    ("homework and quizzes", r"\b(which of the following|choose the correct|true or false|multiple choice|solve|equation|find the (value|slope|angle|area|derivative)|prove that|homework|assignment|exam)\b"),
    ("image prompts", r"\b(image|picture|photo|logo|draw|drawing|illustration|midjourney|stable diffusion|dall-?e|wallpaper)\b"),
    ("fiction and role-play", r"\b(story|stories|episode|fan-?fic\w*|role-?play|character|plot|poem|lyrics|song|joke|dialogue|scene|novel|chapter|pokemon|anime|fictional)\b"),
    ("marketing and social copy", r"\b(description|caption|tweet|post|blog|article|headline|title|slogan|tagline|ad copy|advert\w*|meta|seo|product|newsletter|press release|bio|hashtags?|keywords?)\b"),
    ("letters, emails, documents", r"\b(e-?mail|letter|resume|cv|cover letter|essay|speech|report|proposal|statement|application|contract|policy|presentation|lesson plan)\b"),
    ("names and idea lists", r"\b(names?( for)?|nicknames?|usernames?|ideas?|suggest\w*|brainstorm|list of|recommend\w*)\b"),
    ("plans and schedules", r"\b(plan|schedule|itinerary|routine|diet|workout|budget|roadmap|checklist)\b"),
    ("how-to and advice", r"^(how (do|can|to|should|would|could)|what should|should i|is it (possible|ok|okay|safe|better|worth)|can i|is there (a|an|any)|i want to|i need to|i need|help me|what is the best|what's the best)\b"),
    ("factual question", r"^(what|who|when|where|why|which|define|does|do|is|are|can|tell me)\b"),
    ("other writing and generation", r"^(please )?(write|give|generate|describe|create|make|list|explain|discuss|imagine|compose|draft|provide|prepare)\b"),
    ("greeting only", r"^(hi|hello|hey|good (morning|evening|afternoon))\b"),
]
JOBS = [(name, re.compile(rx, re.I)) for name, rx in JOBS]


def job_of(text: str) -> str:
    for name, rx in JOBS:
        if rx.search(text):
            return name
    return "unclassified (fragments, pasted text, mixed language)"


def opening(text: str, n: int) -> str:
    words = re.findall(r"[a-z']+", text.lower())
    return " ".join(words[:n]) if len(words) >= n else ""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--inp", default=DEFAULT_IN)
    ap.add_argument("--min-users", type=int, default=10)
    ap.add_argument("--opening-words", type=int, default=4)
    args = ap.parse_args()

    prompts = users_total = 0
    job_prompts: collections.Counter = collections.Counter()
    job_users: dict[str, set] = collections.defaultdict(set)
    open_prompts: collections.Counter = collections.Counter()
    open_users: dict[str, set] = collections.defaultdict(set)
    open_via_app: collections.Counter = collections.Counter()
    all_users: set = set()

    with open(args.inp, encoding="utf-8") as fh:
        for line in fh:
            row = json.loads(line)
            prompts += 1
            all_users.add(row["user"])
            job = job_of(row["text"])
            job_prompts[job] += 1
            job_users[job].add(row["user"])
            key = opening(row["text"], args.opening_words)
            if key:
                open_prompts[key] += 1
                open_users[key].add(row["user"])
                open_via_app[key] += bool(row.get("via_app"))
    users_total = len(all_users)

    with open(OUT_JOBS, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["job", "prompts", "share_of_prompts_pct", "distinct_users", "share_of_users_pct"])
        for job, n in job_prompts.most_common():
            writer.writerow([job, n, round(100 * n / prompts, 1), len(job_users[job]), round(100 * len(job_users[job]) / users_total, 1)])

    ranked = sorted(open_users, key=lambda k: -len(open_users[k]))
    kept = [k for k in ranked if len(open_users[k]) >= args.min_users]
    with open(OUT_OPENINGS, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["opening", "distinct_users", "prompts", "pct_sent_by_third_party_apps"])
        for key in kept:
            writer.writerow([key, len(open_users[key]), open_prompts[key], round(100 * open_via_app[key] / open_prompts[key])])

    print(f"{prompts:,} prompts from {users_total:,} users")
    for job, n in job_prompts.most_common():
        print(f"  {100 * n / prompts:5.1f}%  {job}")
    print(f"wrote {OUT_JOBS} and {OUT_OPENINGS} ({len(kept)} openings used by >= {args.min_users} people)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
