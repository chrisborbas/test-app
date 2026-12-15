# Findings from the first run

Run on 14 December 2026. Method and scripts are described in [README.md](README.md).

## In short

1. **Finding the questions works.** 115,542 distinct needs from search
   suggestions alone, in 254 fill-in-the-blank patterns, backed by Reddit, Stack
   Exchange, Hacker News and 46,000 real chatbot prompts.
2. **Finding a question nobody has answered did not.** Nineteen needs were
   checked properly for existing tools. All nineteen already had several,
   including needs that are only months old.
3. **What is left is being better, not being first.** The clearest opening the
   evidence shows is accuracy: competing calculators give different answers to
   the same factual question, and most of them are out of date.

## Top 10 apps worth building

Ten problems from this data that someone already pays to solve. They are ranked
on evidence of demand, proof of payment, how hard a first version is, and how
easily a chatbot replaces it. Every one has competitors, and none has search
volumes yet. The evidence, rivals and way in for each are in `data/top10.csv`
and on the first tab of `report.html`.

| # | App | What people pay today | Main risk |
| ---: | --- | --- | --- |
| 1 | Quotes, bookings and invoices for solo house cleaners, then other one-person trades | ZenMaid $19 to $49 a month plus per-user fees; Jobber $39 to $599 a month; Joist $10 to $32 a month | Crowded. Needs a narrower focus and a lower price than the incumbents, plus steady support |
| 2 | Enquiry capture and follow-up for solo trades: text back missed calls, answer after hours, one list of who to chase | Missed-call text-back $19 to $49 a month; AI receptionists $30 to $300 a month; agencies $297 to $697 a month | The most crowded field on this list. Phone lines, text registration and reliability are real work |
| 3 | Property tax appeal kit: deadline, form and evidence packet for your county, for a flat fee | Ownwell takes 25 to 35 percent of the first year's savings; AppealDesk charges a flat $49 | Needs comparable-sales data county by county, and demand is seasonal |
| 4 | Read-aloud app for PDFs, books and web pages without a yearly subscription | Speechify $139 a year or $29 a month; NaturalReader about $100 to $160 a year | Free options from large companies, and people expect a phone app |
| 5 | Health insurance denial and medical bill appeal builder, paid per appeal | $19 to $20 per appeal at new entrants, $349 to $599 for full packets, lawyers $500 to $2,500 | A chatbot will draft the letter for free, mistakes hurt people, and health documents need careful handling |
| 6 | Pricing and order book for home bakers | Bakesy $9.99 a month; CakeBoss $149 for the first year; pricing spreadsheets $4 to $30 | A small market at a low price |
| 7 | Receipts and mileage for the self-employed, ready for tax time | MileIQ $8 to $14 a month; Everlance about $10 a month or $99.99 a year | Established apps, and automatic mileage needs a phone app rather than a web page |
| 8 | Executor kit: what to do after a death, state by state, with the letters and a running account | Settled $19.99; SwiftProbate $39 to $59; EstateExec $199; Atticus $175 to $499 | Several new entrants, and the rules differ by state |
| 9 | Name change kit for marriage and divorce: every form filled in from one set of answers | Kits sell for $35 to $219 | Incumbents hold the wedding-site partnerships |
| 10 | Training manuals and how-to documents for a first hire | Trainual last listed at $249 a month for ten seats and is now quote-only; Connecteam from $29 a month | The thinnest evidence on this list, and a chatbot drafts a procedure document for free |

Left out on purpose: tracking and cancelling subscriptions (the largest cluster
of searches in the data, 1,108 queries, but led by Rocket Money and built into
banking apps), credit report disputes (444 queries, but US law bars charging in
advance for credit repair), eligibility checkers (they earn from adverts only)
and reseller trackers (several free apps already).

## What changed since the first version of this file

The first version named three things to build first, on the grounds that a
search had found no dedicated tool for them. That was wrong. The search I used
favours well-known sites and did not show the small specialised ones. Checked
again on a real results page and with a deeper search, each of the three had
between five and eight dedicated tools. The shortlist is withdrawn and
replaced by the sections "Who already answers them" and "Where an opening
still exists" below. The demand findings are unchanged.

## What was collected

| Source | Collected | Kept after filtering |
| --- | --- | --- |
| Search autocomplete (Google, Bing, DuckDuckGo; US English), two levels deep on the 32 strongest patterns | 267 seed patterns, 24,446 requests, 183,497 unique suggestions | 153,155 suggestions = **115,542 distinct needs** in 254 patterns |
| Real AI chat logs (WildChat) | 744,149 conversations | 46,224 genuine opening prompts from 25,102 people, Nov 2023 to Jul 2025 |
| Reddit, 15 subreddits, up to 60 days | about 25,800 posts | 1,448 posts asking for a tool or a method |
| Stack Exchange, 4 sites | 97,747 questions | 14,866 with 1,000+ views and no accepted answer |
| Hacker News, Ask HN, 3 years | 5,583 threads | 1,098 asking for a tool or a method (top 300 listed) |

## What people ask

### 1. They ask in fill-in-the-blank patterns

The useful unit is not a keyword, it is a sentence with a gap. Of the 254
patterns mined, 206 have 100 or more different endings.

| Pattern | Endings | On 2+ engines | Examples |
| --- | ---: | ---: | --- |
| is there a way to ___ | 1,193 | 213 | delete all emails in gmail, unsubscribe from all emails, hide orders on amazon, expedite a real id |
| is it cheaper to ___ | 1,179 | 105 | drive or fly, uber or rent a car, build a pc or buy a prebuilt, heat with propane or oil |
| how to dispute ___ / how to appeal ___ | 1,152 / 1,060 | 345 / 247 | medical bills, ez pass violation, move out charges, property tax assessment, health insurance denial |
| checklist for ___ | 1,073 | 285 | changing name after marriage, what to do when a parent dies, real id, moving out of state |
| how to compare two ___ | 1,072 | 367 | lists of names in excel, pdf files side by side, job offers, health insurance plans |
| app to track ___ / how to keep track of ___ | 956 / 814 | 175 / 218 | job applications, mileage for tax purposes, sales at a craft show, grades for homeschooling |
| do i qualify for ___ / am i eligible for ___ | 921 / 920 | 292 / 268 | unemployment if i was fired, cobra if i quit my job, medicaid if i am unemployed, chapter 7 |
| how to find out who ___ | 855 | 209 | has a lien on a vehicle, towed my car, name is on a deed, is garnishing my wages |
| how much do i need to ___ | 840 | 170 | retire at 55, afford a 300k house, make to file taxes, put down on a house |
| sample letter for ___ | 826 | 231 | tenant proof of residency, jury duty excuse, traveling with one parent, selling a car with a lien |
| how much should i charge for ___ | 724 | 147 | cleaning a house, detailing a car, my 3d prints, cake pops, in home daycare, mileage per mile |
| website to check ___ | 686 | 198 | if a business name is taken, if my pc can run a game, neighborhood safety |
| spreadsheet for ___ | 512 | 181 | resellers, rental income and expenses, divorce assets, golf scramble as a team of 4 |
| how to budget for ___ | 388 | 122 | maternity leave, a baby, moving out of parents house, irregular expenses |

All 254 are in `data/families.csv`. 4,019 suggestions are nine words or longer
and confirmed by two engines: these are the long, specific questions, for
example "how to find out who called me on no caller id", "can i afford to
live on my own calculator", "how to keep track of your kids on a cruise".

### 2. The same question repeats with different numbers

181 queries appear with three or more different numbers in them
(`data/templates.csv`). Each is one calculator answering many searches.

| Query shape | Different values seen |
| --- | ---: |
| can i afford a # house on # salary | 42 |
| how much do i need to retire at # | 15 |
| how much should i charge for # chocolate covered strawberries | 13 |
| how much should i charge for # cake pops | 11 |
| how long will it take to lose # pounds | 11 |
| how much do i need to make to afford # rent | 9 |

### 3. Search and communities agree on a few themes

- **Pricing your own work.** 724 "how much should I charge for" searches, plus
  r/smallbusiness threads on pushback over prices (92 and 90 comments), "what do
  you use for quotes and invoices?" (89), and r/Bookkeeping "How do you price
  your jobs?".
- **Tracking something without adopting a big system.** Books, car
  maintenance, job applications, orders, rent, leads. On Reddit: "How do you
  keep track of customer enquiries? I'm outgrowing Excel" (86 comments), "What
  do you use to track books you read?" (52).
- **Getting paid late.** r/smallbusiness "invoicing and chasing late payments"
  (85 comments), Hacker News "How do you handle clients who don't pay on time?"
  (50), and a Stack Exchange question on what late fee to charge with 16,700
  views.
- **Selling on the side.** Reseller spreadsheets, mileage for delivery work,
  custom orders, craft-fair sales, recipe costing for home bakers.
- **Spreadsheet formulas.** 595 "excel formula to" searches, steady threads on
  r/excel and r/googlesheets, and people asking chatbots for formulas.

### 4. What people ask AI

Published research first. OpenAI's study of 1.5 million ChatGPT conversations
(September 2025) found about three quarters are practical guidance, seeking
information, or writing; 49% of messages ask for something, 40% ask the model
to do something, and about 70% of use is not for work. Anthropic's 2026
Economic Index reports find computer and mathematical tasks, mostly coding,
are the largest group on Claude: 35% of conversations in February 2026.

Our own sample of 46,224 real opening prompts adds the specifics. The openings
repeated by the most people are small, fixed jobs:

| Prompt starts with | Different people |
| --- | ---: |
| generate cool gaming nicknames ... | 448 |
| translate the following text ... | 219 |
| respond to this message ... | 170 |
| generate a description with ... | 141 |
| explain the following text ... | 113 |
| create a title ... | 105 |
| put in better sentence ... | 27 |

The first of those arrives through someone else's app, which sends each
request to the model for the user. A nickname generator built on a chatbot had
448 users in this sample alone: single-purpose wrappers get used.

Tool-shaped requests seen while reading problem-style prompts (paraphrased):
a Sheets formula that turns a date into a weekday; adding a prefix to a folder
of file names; a morning email of new job listings from one site; an automatic
reply to marketplace buyers; a reading passage with comprehension questions on
a set topic; a compound growth rate from five yearly figures; turning a
picture into an outline for cutting; a price comparison of AI model providers.
The sample leans heavily towards programmers, so treat it as colour.

What people ask Google *about* AI is its own list. "can chatgpt ___" has
529 endings: open links, open zip files, listen to audio, watch videos, remove
watermarks, send emails, make PowerPoints, add events to a calendar. "is there
an ai that ___" has 149: summarizes YouTube videos, transcribes audio, applies
to jobs for me, remembers conversations, is private, works offline.

### 5. Two things worth knowing from the community data

- **"Is this a scam?"** On the personal-finance Stack Exchange, fifteen of the
  top fifty unresolved questions (by views per year) are someone describing a
  message or an offer and asking that. Large security brands have checkers.
- **A tiny tool can own a question.** "How can I find out when I subscribed to
  a YouTube channel?" has 704,000 views on Stack Exchange with no accepted
  answer. Today several of the guides that answer it point to the same small
  third-party site.

## Who already answers them

Nineteen needs were checked with a deeper web search or on a real results
page. Every one had dedicated tools. The full list with site names is in
`data/competition_checks.csv`.

| Need | Dedicated tools and pages found |
| --- | --- |
| Budget for maternity leave | 8 calculators |
| What to charge for laser engraving | 7, three of them sites devoted to pricing for makers |
| What to charge for cake pops | 5, led by a site devoted to bakery pricing |
| Uber or rental car | 6 calculators |
| Reseller profit tracker | 7 free apps and templates |
| Unemployment after being fired or quitting | 8 fifty-state guides, 2 of them with a quiz |
| Landlord's rent letter for food stamps | 8 templates and fill-in generators |
| Print text messages for court | 6 commercial products |
| Homeschool gradebook | 4 |
| Order tracking for home bakers | 6 products, most of them paid |
| Trump account calculator (accounts new in 2026) | 2, plus guides from four large financial brands |
| Student-loan RAP calculator (plan opened 1 July 2026) | 6, plus the government's own |
| Track raffle tickets sold | 5 |
| Who towed my car | 3 directories built for the question |
| Alert when a college class opens up | 6 |
| Compare grocery prices | 6 |
| Replace Microsoft Publisher (retired October 2026) | A site devoted to it, plus six guides |
| Dispute an E-ZPass violation | 4, one a site devoted to toll disputes |
| Paid family leave benefit by state | 6 calculators and guides |

Four things stand out.

- **The competition is sites built for one topic.** Their addresses say what
  they are: bakery pricing, toll disputes, towed cars, one student-loan plan,
  one retired Microsoft product. A hub of unrelated small apps is not what
  shows up.
- **Behind them are calculator farms**: sites with hundreds of generated
  calculators that cover nearly every query in this data.
- **They are fast.** A loan plan that opened in July had six calculators by
  December. A product retired in October already had a site built around it.
- **They are often wrong or stale.** This is the opening, and it is covered in
  the next section.

Two conclusions follow. Small new sites do reach the results for specific
questions, so the idea that specific questions are easier to market holds up.
And "nobody has built this yet" is not available as a reason to build: other
people are mining the same signals with the same tools.

## Where an opening still exists

In order of how well the evidence supports each. The reasoning is mine; the
facts under each are from the run.

### 1. Being right where the others are sloppy

Paid family leave pays a weekly amount capped at a figure each state resets
every year. For 2026 the competing calculators disagree on that cap in at
least six states. For Oregon the search found pages giving $1,692, $1,636 and
$1,523. Oregon's own notice confirms $1,692.16 from 28 June 2026, up from
$1,636.56, so $1,636 is last year's figure and $1,523 is older still. For
Colorado the pages give $1,448, $1,381 and $1,100; the current cap is
$1,448.02 from 1 July 2026, up from $1,381.45.

The same pattern showed up elsewhere: student-loan calculators that contradict
each other on which older loans qualify for the new plan, fifty-state
unemployment guides whose details do not match, and a maternity-leave
calculator whose own worked example does not add up.

These tools are generated once and left. Any answer that depends on a number
or rule that changes every year goes stale on them. A tool that shows the
current figure, the date it took effect and a link to the official notice is
better in a way a visitor can check, and that a journalist, a forum answer or
an AI assistant has a reason to cite.

Needs in this data that depend on such a figure: paid leave by state,
unemployment benefit by state, income limits for food stamps and Medicaid,
"how much should I charge for mileage" (the tax-office rate), retirement
withdrawal and contribution limits, deadlines for disputing tolls and tickets
by state.

### 2. One topic, done completely

Because what ranks is a site about one thing, the unit to build is a topic,
not an app: every variation of one pattern, on pages that link to each other.
`data/families.csv` is the menu. Pick by which topic you can keep accurate,
not by which looks emptiest.

### 3. Jobs people already pay for

Crowded, but the money is real, and a newcomer can win on price or on doing
the whole job.

| Job | What is sold today |
| --- | --- |
| Changing your name after marriage | Form-filling kits, $35 to $219 |
| Appealing a property tax assessment | $49 per property |
| Managing custom orders for a home bakery | From about $10 a month; one product $149 for the first year |
| Pricing baked goods | Spreadsheets at $4 to $30; an iOS app at $59.99 |
| Dividing assets in a divorce | Spreadsheets at $2 to $72 |
| Printing text messages for court | Six commercial products |
| Converting bank statements to spreadsheets | Many dedicated services |

### 4. Signals nobody else has

Everything in this run comes from public data that every competitor can also
mine. A search box on the hub that logs what visitors look for and do not find
is private data. So is anything you know from your own work.

### Not an opening: racing to new needs

I expected new laws and retired products to be the gap. They are covered
within months. The pipeline's "new since last run" flag is still worth having,
but the head start it buys is weeks.

## What I would do

1. Build the first item on the list. Start with the free quote calculator that
   house cleaners already search for, then charge monthly for sending quotes,
   taking bookings and invoicing, priced under the $19 a month the best-known
   cleaning specialist starts at. The second item, catching missed enquiries,
   is the next feature for the same customer.
2. Before building, look up monthly search volume for its main queries in a
   keyword tool. That is the one number this run could not produce.
3. If a one-time payment suits better than a subscription, the property tax
   kit is the quicker test: a flat fee against a rival that takes a quarter to
   a third of the saving.
4. Add a search box to your own site and log what people look for and do not
   find. Nobody else has that data.

## Limits of this run

- No search volumes, only evidence that a query is common enough to be suggested.
- Nineteen competition checks, done by hand. The automated checker
  (`check_serp.py`) is written and its parsing was tested on live pages, but
  DuckDuckGo refused every request from the cloud server during the run, so it
  has not been run at scale.
- The stale figures on competing sites come from a search summary of those
  pages. I confirmed the correct Oregon and Colorado figures against state and
  insurer notices, but did not open each competing page.
- US English only.
- The Reddit archive timed out on five busy subreddits, which were covered for
  39 to 57 days instead of 60, and on r/personalfinance after 6.
- The Stack Exchange data ends in March 2024 and the AI chat data in July 2025.
- The AI sample is one free chat interface, not ChatGPT or Claude users at large.

## Sources

Research cited:
[OpenAI, How people are using ChatGPT](https://openai.com/index/how-people-are-using-chatgpt/) ·
[Anthropic Economic Index, March 2026](https://www.anthropic.com/research/economic-index-march-2026-report) ·
[Semrush, ChatGPT search insights](https://www.semrush.com/blog/chatgpt-search-insights/) ·
[Ahrefs, AI Overviews reduce clicks by 58%](https://ahrefs.com/blog/ai-overviews-reduce-clicks-update) ·
[Seer Interactive, AIO impact on Google CTR, 2026 update](https://seerinteractive.com/insights/aio-impact-on-google-ctr-2026-update)

Data:
[WildChat-4.8M](https://huggingface.co/datasets/allenai/WildChat-4.8M) (Allen Institute for AI, ODC-BY) ·
[Stack Exchange data dump](https://archive.org/details/stackexchange) (CC BY-SA) ·
[Arctic Shift Reddit archive](https://arctic-shift.photon-reddit.com) ·
[Hacker News Search API](https://hn.algolia.com/api)

Paid leave figures:
[Oregon Employment Department, minimum and maximum weekly benefit amounts, 29 May 2026](https://www.oregon.gov/employ/NewsAndMedia/Press%20Releases%20Archives/05.29.26%20Minimum%20Maximum%20Weekly%20Benefit%20Amounts.pdf) ·
[Littler, mid-year paid family and medical leave update, June 2026](https://www.littler.com/news-analysis/asap/mid-year-paid-family-medical-leave-update-june-2026) ·
[Guardian, Colorado, Oregon and Maine wage updates](https://www.guardianlife.com/absence-management/blog/co-or-me-updates-to-saww)

Competing tools named above (all 19 checks, with every site, are in `data/competition_checks.csv`):
[BakeProfit](https://bakeprofit.com) ·
[MakerGauge](https://makergauge.com/guides/laser-engraving-pricing-calculator) ·
[Tera Calculators, Uber vs rental car](https://www.teracalculators.com/calculators/uber-rental/) ·
[Student Loan Planner RAP calculator](https://www.studentloanplanner.com/repayment-assistance-plan-rap-calculator/) ·
[Federal Student Aid repayment plans](https://studentaid.gov/manage-loans/repayment/plans) ·
[Trump Account Tools](https://trumpaccounttools.com/trump-account-calculator/) ·
[Publisher Rescue](https://publisherrescue.com/en/microsoft-publisher-alternatives) ·
[Dispute My Toll](https://disputemytoll.com/guide/dispute-ezpass) ·
[Towed Car by City](https://towedcarbycity.com/) ·
[Paid Leave Calc](https://paidleavecalc.com/) ·
[AppealDesk](https://www.appealdesk.com/) ·
[NewlyNamed](https://newlynamed.com/products/name-change-after-marriage) ·
[Bakesy](https://foodbusinessapps.com/sites/site/bakesy)

Community threads quoted:
[quotes and invoices](https://www.reddit.com/r/smallbusiness/comments/1y84k1s/) ·
[outgrowing Excel](https://www.reddit.com/r/smallbusiness/comments/1yebn2e/) ·
[chasing late payments](https://www.reddit.com/r/smallbusiness/comments/1ycuu1y/) ·
[clients who don't pay on time](https://news.ycombinator.com/item?id=47638685) ·
[when did I subscribe to a YouTube channel](https://webapps.stackexchange.com/q/59994)
