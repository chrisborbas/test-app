# Problem mining

A repeatable way to find specific problems people are already asking Google and
AI assistants to solve, so that whatever gets built for the app hub has demand
before the first line of code.

The first run (14 December 2026) is written up in [FINDINGS.md](FINDINGS.md).
To browse the results, open `report.html` in a browser. It opens on the ten app
ideas most worth building, then holds the summary and every table, each one
searchable, filterable and sortable.

## The idea

People state what they need in three places: a search box, a chat box, and a
forum post. Each leaves a trace that can be collected. The work is to collect
those traces at scale, throw away everything that is not a problem a small web
app can solve, and check what already exists for the rest.

A problem is worth a build when it passes five tests:

1. **Someone already types it.** There is a real query, post or prompt, in the
   person's own words. No guessing what people "might" want.
2. **It is specific.** "How much should I charge for laser engraving", not
   "pricing". Long, specific questions have less competition and tell you
   exactly what the landing page should say.
3. **The answer has to be worked out or produced.** A number from their inputs,
   a converted file, a filled-in letter, a list that is kept up to date. If the
   answer is a fact, an AI overview shows it above your page and nobody clicks
   (see "Why tools, not articles" below).
4. **What exists today is beatable.** Expect something to exist: in the first
   run, all 19 needs that were checked properly already had dedicated tools.
   The question is whether those are thin, wrong, paywalled or awkward, and
   whether you can be clearly better.
5. **One build serves many searches.** The best finds are fill-in-the-blank
   patterns: "how much should I charge for ___" has 724 different endings.
   One calculator engine, hundreds of pages.

## Where the questions are

| Source | What it gives you | Demand signal | Script |
| --- | --- | --- | --- |
| Search autocomplete (Google, Bing, DuckDuckGo, YouTube) | The exact wording of real searches, at scale. Free, no key. | Offered by 2+ engines; asked in several wordings | `mine_autocomplete.py` |
| AI chat logs (WildChat, 3.2M public conversations) | What people hand to a chatbot, and which requests are repeated word for word | Number of different people opening with the same words | `mine_ai_prompts.py`, `analyze_ai_prompts.py` |
| Reddit | The problem in people's own words, what they use today, what annoys them about it | Comment count | `mine_reddit.py` |
| Stack Exchange | Questions that keep getting search traffic and were never answered well | Views per year, no accepted answer | `mine_stackexchange.py` |
| Hacker News | What developers and founders cannot find a tool for | Comments + points | `mine_hn.py` |

**About "what people ask AIs".** No AI company publishes its query logs, so
there are four stand-ins, in order of usefulness:

1. *Public conversation datasets.* WildChat is the largest that is open. It is a
   skewed sample (a free GPT front-end, 2023 to mid-2025) but it is real people.
2. *Search suggestions about AI.* People type "can chatgpt ___", "is there an ai
   that ___", "chatgpt prompt for ___" into Google. Those are in `seeds.txt`
   under `[ai-tasks]` and returned about 4,500 distinct completions.
3. *Usage studies the vendors publish* (OpenAI's "How people use ChatGPT",
   Anthropic's Economic Index). Good for proportions, useless for specifics.
4. *Your own logs.* Once the hub is live, a search box on it becomes the best
   source there is: every query that finds nothing is a request.

**Sources worth checking by hand** (not automated here, either because they
block servers or because a person reads them better):

- Google's "People also ask" box and "Related searches" for a shortlisted query.
- Google Trends, "Rising" related queries: new demand before competitors arrive.
- Etsy and Gumroad bestsellers for "spreadsheet" and "template". When people pay
  $10 for a spreadsheet, they are paying for an app that does not exist yet.
- One- to three-star reviews of the apps that currently solve the problem.
- Google Search Console for the hub itself, once it has pages: queries with
  impressions and no clicks are problems you almost answer.

## Running it

Python 3.10+. The miners use only the standard library, except two that read
archive formats: `pip install pyarrow py7zr`.

```bash
# 1. Collect
python3 research/mine_autocomplete.py          # ~18,000 requests, ~25 minutes
python3 research/mine_hn.py                    # ~1 minute
python3 research/mine_stackexchange.py         # downloads ~280 MB of dumps
python3 research/mine_reddit.py --days 60      # ~45 minutes, rate-limited archive
python3 research/mine_ai_prompts.py            # downloads ~5 GB of chat logs

# 2. Reduce
python3 research/build_candidates.py           # candidates.csv, families.csv, templates.csv
python3 research/build_community_lists.py      # hn_top.csv, reddit_top.csv, stackexchange_top.csv
python3 research/analyze_ai_prompts.py         # ai_jobs.csv, ai_openings.csv

# 3. Check who already answers the ones you like (run from a home connection)
python3 research/check_serp.py --queries my_queries.txt   # serp_checks.csv

# 4. Put everything in one page
python3 research/build_report.py               # report.html
```

Raw downloads go to `research/data/raw/` and `research/data/cache/`, which are
git-ignored: they are large, and the chat logs are other people's messages.
Everything in `research/data/*.csv` is small, aggregated and committed.

### What the output files are

| File | Read it for |
| --- | --- |
| `report.html` | Everything below in one page you can sort, search and filter. Built by `build_report.py` from `report.template.html` and the data files, so rebuild it after a new run rather than editing it. |
| `data/families.csv` | **Start here.** One row per pattern, with how many different endings people give it and examples. This is where multi-page opportunities show up. |
| `data/templates.csv` | Queries repeated with different numbers ("can I afford a # house on # salary"). Each row is one calculator that answers many searches. |
| `data/candidates.csv` | The top 10,000 individual needs, scored. Head terms float to the top, so filter: `words >= 6`, `shape != content`, engines containing `+`. |
| `data/reddit_top.csv`, `hn_top.csv`, `stackexchange_top.csv` | Community evidence, most-discussed first, with links. |
| `data/ai_openings.csv` | The ways hundreds of different people start a chatbot prompt: repeated jobs a single-purpose tool could do. |
| `data/ai_jobs.csv` | A rough split of chatbot prompts by type of job. About a third cannot be classified by simple rules, so use it for proportions only. |
| `data/summary.json` | The totals for the run: requests, suggestions, distinct needs, patterns. |
| `data/snapshots/` | Every suggestion kept on a given date, so the next run can flag what is new. |
| `data/top10.csv` | The ten app ideas judged most worth building, with what people pay today, the evidence, the rivals and the main risk. Written by hand from the rest; edit it and rebuild the report. |
| `data/competition_checks.csv` | The 19 needs checked by hand in the first run, with the tools found for each. |
| `data/serp_checks.csv` | Written by `check_serp.py`: a verdict per query and the sites behind it. |

### Pointing it at a niche

The seed list is general on purpose. To go deep on one audience or topic, add a
group to `seeds.txt` (the file explains the three pattern forms) or pass seeds
on the command line:

```bash
python3 research/mine_autocomplete.py --seed "how much should i charge for" --depth 2
python3 research/mine_autocomplete.py --seed "^ for dog groomers" --seed "dog grooming how to"
python3 research/mine_reddit.py --subs doggrooming,petsitting --days 180
```

`--depth 2` takes the strongest suggestions and asks the engines to keep
completing them, which is how you reach the really long questions.

## Judging a candidate

The scripts sort; they do not decide. For each candidate that survives a first
read, answer six questions. Two "no"s and it is out.

| Question | How to answer it |
| --- | --- |
| Is the demand real? | Suggested by two or more engines, several wordings, or a community thread with real discussion. Then confirm monthly volume in a keyword tool (Google Keyword Planner is free with an Ads account). |
| Is it a tool, not an article? | Would a correct answer differ from person to person, or need their file? If everyone gets the same answer, it is content. |
| Is the first page beatable? | Search it properly (see below) and assume dedicated tools exist. Open the top three and use them. Are they accurate, current, usable on a phone, free without an account? An opening is a first page where the honest answer is no. |
| Can it earn? | Someone sells a spreadsheet, kit or service for it; or the visitor is about to spend money (moving, insurance, hiring); or it is a daily-use tool worth a subscription. |
| Can it ship in a week? | First version only. No accounts, no data licences, no fifty-state legal research. |
| Does it survive AI answers? | If pasting the question into a chatbot fully solves it, the tool needs something the chatbot lacks: saved state, a file in and a file out, a rule table kept current, or a result worth sharing as a link. |

### Checking competition

The first run got this wrong before it got it right, so the lesson is written
down here. A quick search through an AI assistant's search tool returned
well-known sites and left out the small specialised ones. On that evidence
three needs looked unserved. A real results page showed four to eight
dedicated tools for each of them.

So check on a real results page, for the query exactly as people type it and
again with the tool word added ("... calculator", "... template"):

```bash
python3 research/check_serp.py --queries my_queries.txt
python3 research/check_serp.py --from-candidates 100 --shapes calculator,tracker --min-words 6
```

`check_serp.py` reads the first page of DuckDuckGo results for each query and
sorts them into `open`, `thin`, `contested` and `crowded`, listing the sites it
counted so you can see why. Run it from a home connection: DuckDuckGo refused
every request from the cloud server used for the first run. It reads titles,
not pages, and it is not Google, so finish by looking at Google yourself for
anything that survives.

What a first page looks like now:

- **Sites built for one topic.** A domain named after the question, with a
  guide and a calculator for every variation. These are the real competition.
- **Calculator farms.** Sites with hundreds of generated calculators. Thin, and
  sometimes wrong, but present for almost every query.
- **Established brands**, for anything with money in it.

A tool existing does not settle it. Use the top three. The openings found so
far are in quality: a worked example that does not add up, sites that
contradict each other on a rule, six states where competing calculators
show different benefit amounts.

Then ask a chatbot the same question and note which sites it cites. Being the
tool an assistant links to is the new first position.

A free, no-account version is also a real position where the first page is
paid: 250 distinct searches end in "without signing up" and 341 in "no sign up".

## Keeping it going

Run the autocomplete miner with `--refresh` and rebuild, weekly if you want to
compete on new needs. From the second run on, `candidates.csv` marks every need
that was not in the previous snapshot (`new_since_last_run`). Use the same
seeds and depth each time, or a suggestion will look new only because you asked
a question you had not asked before.

Do not expect a long head start. A student-loan plan that opened in July 2026
had six dedicated calculators by December, and a product retired in October
already had a site built around replacing it. The window on a new need is
weeks.

Every shipped tool should also record what people searched for on the hub and
did not find. That list replaces all of the above as soon as there is traffic.

## Why tools, not articles

Two measured shifts shape what is worth building:

- Google now answers many informational queries itself. Ahrefs measured a 58%
  drop in clicks to the top result when an AI Overview is shown (December 2025
  against December 2023, 300,000 keywords). Seer Interactive found the decline
  levelled off in early 2026, but did not reverse.
- People ask assistants longer questions than they ask search engines. Semrush
  measured an average ChatGPT prompt of 23 words, against about 4 for a Google
  search.

An article that states a fact loses its click to the overview. A page that
computes, converts or generates still has to be visited. So the seed patterns
here are biased toward "doing" queries on purpose.

## Limits

- **No volumes.** Autocomplete proves a query is common enough to be suggested,
  not how common. Treat the score as a sort order.
- **US English only** in the first run. `--gl` and `--hl` change that.
- **Competition checks are the weak point.** Nineteen needs were checked
  properly, by hand. The automated checker could not run from the cloud server,
  so the other 86,000 are unchecked. Nothing here proves a market is empty.
- **Old and skewed samples.** The Stack Exchange dump ends March 2024. WildChat
  ends July 2025 and over-represents developers, students and non-US users.
- **Reddit coverage is partial.** The archive times out on busy subreddits, so
  some were scanned for fewer than the requested days; the script reports the
  span it actually covered.
