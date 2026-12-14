# Findings from the first run

Run on 14 December 2026. Method and scripts are described in [README.md](README.md).

## What was collected

| Source | Collected | Kept after filtering |
| --- | --- | --- |
| Search autocomplete (Google, Bing, DuckDuckGo; US English) | 267 seed patterns, 18,011 requests, 133,016 unique suggestions | 107,627 suggestions = **86,136 distinct needs** in 254 patterns |
| Real AI chat logs (WildChat) | 744,149 conversations | 46,224 genuine opening prompts from 25,102 people, Nov 2023 to Jul 2025 |
| Reddit, 15 subreddits, up to 60 days | about 25,800 posts | 1,448 posts asking for a tool or a method |
| Stack Exchange, 4 sites | 97,747 questions | 14,866 with 1,000+ views and no accepted answer |
| Hacker News, Ask HN, 3 years | 5,583 threads | 1,098 asking for a tool or a method (top 300 listed) |

Then 36 web searches to see what already ranks for the most promising
candidates. That step is thin on purpose (one search each), so read every
competition statement below as "what one search on that day showed".

## What the data says

### 1. People ask in fill-in-the-blank patterns

The useful unit is not a keyword, it is a sentence with a gap. Of the 254
patterns mined, 204 have 100 or more different endings. A pattern with
hundreds of endings is one tool with hundreds of landing pages.

| Pattern | Endings | On 2+ engines | Examples |
| --- | ---: | ---: | --- |
| how much should i charge for ___ | 361 | 136 | cleaning a house, dog sitting, pressure washing, cake pops, laser engraving, my 3d prints, headshots, tutoring, dtf shirts, ugc content |
| do i qualify for ___ / am i eligible for ___ | 605 / 603 | 237 / 213 | unemployment if i was fired, snap, medicaid in texas, chapter 7, italian citizenship, cobra if i quit my job, expungement |
| how to dispute ___ / how to appeal ___ | 571 / 579 | 217 / 205 | medical bills, ez pass violation, move out charges, property tax assessment, health insurance denial, parking ticket |
| sample letter for ___ | 577 | 214 | tenant proof of residency, jury duty excuse, traveling with one parent, unpaid salary from employer, work accommodation |
| is it cheaper to ___ | 553 | 71 | drive or fly, uber or rent a car, wrap or paint a car, heat with propane or oil, make your own bread |
| how to keep track of ___ / app to track ___ | 489 / 450 | 185 / 149 | books i own, job applications, mileage for doordash, grades for homeschooling, rent payments, orders for small business |
| how to compare two ___ | 532 | 219 | pdf files, excel sheets, json files, job offers, health insurance plans |
| spreadsheet for ___ | 314 | 142 | resellers, ebay sellers, wedding guest list, rental income and expenses, divorce assets, paying off debt |
| how to budget for ___ | 212 | 106 | maternity leave, a baby, a wedding, first apartment, irregular expenses, disney world |
| how to find out who ___ | 489 | 146 | owns a property, towed my car, has a lien on a vehicle, is garnishing my wages |
| excel formula to ___ | 595 | 225 | separate first and last name, keep a running balance, count cells with text |
| ___ to csv / ___ to excel | 130 / 143 | n/a | bank statement pdf, vcf, qif, qfx, ics, kml, gpx, spotify playlist |
| ___ no sign up / ___ without signing up | 341 / 250 | n/a | qr code generator, edit pdf, ai image generator, convert pdf to word, quiz maker |

("On 2+ engines" is not available for patterns that end with the fixed words,
because only Google can complete the start of a query.) All 254 are in
`data/families.csv`.

### 2. The same question repeats with different numbers

112 queries appear with three or more different numbers in them. Each is a
calculator that answers a whole set of searches from one page.

| Query shape | Different values seen |
| --- | ---: |
| can i afford a # house on # salary | 15 |
| how much do i need to retire at # | 11 |
| how long will it take to lose # pounds | 11 |
| how long will it take to cook / thaw a # lb turkey | 9 each |
| how much should i make to afford # rent | 8 |
| what size wire do i need with a # amp breaker | 5 |
| how much should i feed a # month old kitten | 4 |

These particular ones are crowded with existing calculators, but the method
finds them mechanically: see `data/templates.csv`.

### 3. Search and communities agree on a few themes

A need that shows up independently in two sources is far more trustworthy than
one that shows up loudly in one.

- **Pricing your own work.** 361 "how much should I charge for" searches, plus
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

### 4. Nearly every obvious calculator exists, and tiny sites rank for them

This is the most important thing the competition checks turned up. In result
after result there were single-purpose tools on free hosting: an HDHP-vs-PPO
calculator on `pages.dev`, a QFX converter on `pages.dev`, late-fee and
recipe-cost calculators on `github.io`. Building a small tool now costs almost
nothing, so other people are running this same play.

Two consequences:

- It works. A page with no brand and no budget reaches the first page for a
  specific question. That is the opening for the hub.
- A calculator alone is not an advantage. What is hard to copy is a rule table
  someone keeps current (50 states), doing the whole job (the finished letter,
  the converted file), privacy ("your file never leaves your browser"), and
  breadth from one engine (300 pages, not 1).

### 5. People pay for spreadsheets and kits

Where a spreadsheet is on sale, there is a job people will pay to have done.

| Job | What is sold today |
| --- | --- |
| Pricing baked goods | Etsy and Payhip spreadsheets, about $4 to $30; an iOS app at $59.99 |
| Tracking reseller inventory and profit | Etsy spreadsheets, a few dollars each |
| Dividing assets in a divorce | Etsy spreadsheets, about $2 to $72 |
| Changing your name after marriage | Form-filling kits, $35 to $219 |
| Appealing a property tax assessment | $49 per property |

### 6. What people ask AI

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

What people ask Google *about* AI is its own gap list. "can chatgpt ___" has
529 endings: open links, open zip files, listen to audio, watch videos, remove
watermarks, send emails, make PowerPoints, add events to a calendar. "is there
an ai that ___" has 149: summarizes YouTube videos, transcribes audio, applies
to jobs for me, remembers conversations, is private, works offline. Each is
something people expected the chat box to do and found it did not.

### 7. Two things worth knowing from the community data

- **"Is this a scam?"** On the personal-finance Stack Exchange, fifteen of the
  top fifty unresolved questions (by views per year) are someone describing a
  message or an offer and asking that. Large security brands have checkers, so it is not a
  gap, but it is one of the clearest recurring needs in the whole run.
- **A tiny tool can own a question.** "How can I find out when I subscribed to
  a YouTube channel?" has 704,000 views on Stack Exchange with no accepted
  answer. Today several of the guides that answer it point to the same small
  third-party site. That is the position to aim for: the tool the articles and the
  assistants link to.

## Shortlist

Ranked by how soon each could be live and learning. "Gap" means my search
found no dedicated tool; it does not mean none exists.

### Build first: small, and a gap showed up

**1. Parental-leave budget calculator.**
"how to budget for maternity leave" is suggested by all three engines, beside
"a baby", "a newborn", "daycare" and "can i afford a baby calculator". The
search returned only articles from banks and parenting sites, no calculator.
First version: weeks of leave, what is paid and at what rate, monthly costs,
then the gap and how much to save each month until the due date. Later:
state paid-leave benefit estimates, which is the part nobody else will bother
to keep current. Visitors are about to spend heavily, which advertisers pay for.

**2. "Is it cheaper to ___?" calculators, starting with Uber against a rental car.**
553 endings. For Uber or rental car the search found articles and an old
own-a-car-or-Uber calculator, nothing that takes your trip and answers. Each
one is a few inputs and a verdict, so ten can ship in a week from one
comparison component: drive or fly, make or buy, propane or oil, wrap or
paint. Avoid rent-or-buy and lease-or-buy, where banks already rank.

**3. "What should I charge?" for makers and odd jobs.**
The head of this pattern is taken: house cleaning, dog sitting and pressure
washing return Jobber, Housecall Pro, Care.com and a zip-code rate tool. The
tail is not. Laser engraving returned equipment sellers' blog posts, a forum
thread and two bare-bones calculators; baked goods returned one free
calculator from a software vendor, then paid spreadsheets and a $59.99 app. One
cost-plus engine (materials, time, overhead, fees, margin) with presets per
product covers cake pops, stickers, resin art, DTF shirts, 3D prints, gift
wrapping, embroidery. It also leads somewhere: the same person next needs a
quote ("quote template for ___", 50 endings), a contract (167), and a way to
track orders.

### Build next: a real product, clearer money

**4. Profit tracker for resellers and makers.**
Search for a free reseller spreadsheet and the results are paid Etsy listings
and what looks like a spam page on a university museum's web address. Reddit has the same request
in plain words: "a super simple app to track income vs expenses for multiple
projects". Several new phone apps exist; I did not survey the subscription
tools. This one needs saved data and sign-in. The hub already has a database
layer but no sign-in, so that comes first. It is the natural paid tier above
the free calculators in item 3.

**5. Private converters for personal data files.**
QFX, QIF, VCF, ICS, KML and GPX to CSV or Excel. Page one is a mix of
software-download portals, paid desktop utilities and sites that take an
upload. Browser-only converters are starting to appear, so this window is
closing. Each is a few hours of work and costs nothing to host. Earnings are
thin; build them for traffic and links, not income.

### Later: strong demand, but wrong answers hurt people

**6. Dispute and appeal letters.** About 1,150 endings across the two
patterns. People already pay ($49 per property-tax appeal), and nonprofits
offer free insurance-appeal generators. Needs rules per state or per insurer.

**7. Eligibility checkers.** About 1,200 endings. For "unemployment if I was
fired or quit" and for expungement across states, the search found articles
and single-state or law-firm tools but no general checker. Valuable, and every
rule has to be sourced and kept current.

**8. Letters where spam ranks.** A landlord's rent-verification letter for a
food-stamp application returned junk PDFs on unrelated domains. Trivial to
build properly. Little money in it; real goodwill.

### Strong demand, not yet checked

Tracking books owned, a car maintenance log, a subscription list, job
applications. Each appeared in three or four patterns and on Reddit. Known
apps exist for all four, so check before building.

### Crowded: skip

Rent split by income, job-offer comparison, invoice late-fee calculators,
recipe cost, HDHP against PPO, bank-statement PDF to Excel, Spotify playlist
to CSV, blood-test trackers, state-residency day counters, child travel
consent letters, after-death checklists, name-change kits. Each returned
several established or specialised tools.

## What I would do

1. Take items 1 to 3 and look up monthly volume for their main queries in a
   keyword tool. That is the one number this run could not produce.
2. Build the best of them as a page in the hub, titled with the query itself.
3. Add a search box to the hub and log what people type. Within weeks that log
   is a better source than anything here.
4. Re-run the miner in a month. The second run marks queries that did not
   exist in this one.

To go deeper on any pattern first:

```bash
python3 research/mine_autocomplete.py --seed "how much should i charge for" --depth 2
```

## Limits of this run

- No search volumes, only evidence that a query is common enough to be suggested.
- One search per competition check, read through a search tool's summary.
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

Competition examples mentioned:
[Jobber house cleaning calculator](https://getjobber.com/free-tools/house-cleaning-cost-calculator/) ·
[Time To Pet rate calculator](https://www.timetopet.com/dog-sitting-rate-calculator) ·
[Craftybase cake pricing calculator](https://craftybase.com/cake-pricing-calculator) ·
[xTool laser engraving price calculator](https://www.xtool.com/blogs/business-ideas/free-laser-engraving-price-calculator) ·
[Money, Uber vs rental car](https://money.com/uber-rental-cars-which-cheaper/) ·
[Discover, budgeting for maternity leave](https://discover.com/online-banking/banking-topics/budgeting-for-maternity-leave) ·
[AppealDesk](https://www.appealdesk.com/) ·
[Triage Health Appeals Navigator](https://triagecancer.org/appeals-navigator) ·
[NewlyNamed](https://newlynamed.com/products/name-change-after-marriage) ·
[Exportify](https://www.GitHub.com/watsonbox/exportify)

Community threads quoted:
[quotes and invoices](https://www.reddit.com/r/smallbusiness/comments/1y84k1s/) ·
[outgrowing Excel](https://www.reddit.com/r/smallbusiness/comments/1yebn2e/) ·
[chasing late payments](https://www.reddit.com/r/smallbusiness/comments/1ycuu1y/) ·
[income vs expenses for multiple projects](https://www.reddit.com/r/AppIdeas/comments/1xmax7d/) ·
[clients who don't pay on time](https://news.ycombinator.com/item?id=47638685) ·
[when did I subscribe to a YouTube channel](https://webapps.stackexchange.com/q/59994)
