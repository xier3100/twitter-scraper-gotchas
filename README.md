[中文版 / 简体中文](README.zh-CN.md)
# Twitter Scraper - X Scraper: The Practical Gotchas Guide

> An independent, community-written guide for `apidojo/tweet-scraper`.
> Not affiliated with, endorsed by, or connected to API Dojo or Apify.
> Based on the Actor's official README and 21 real user reviews (as of Dec 2026).

## TL;DR

This Actor works. It is fast, and 139,000+ users rely on it. **But its free tier is engineered to fail for first-time users.**

Three things to know before you run anything:

1. **The free tier cannot call the Actor via API** — web console only.
2. **Free tier caps every run at 10 items** — setting `maxItems: 100` does nothing.
3. **The advertised $0.40/1,000 is the paid-tier price** — free-tier effective pricing is ~100x higher. Six of 21 reviews complain about exactly this.

---

## 1. The pricing trap (most complained-about)

### Advertised pricing

| Tier | Monthly | Per 1,000 items |
|---|---|---|
| Free | $0 | see below |
| Starter | $19/mo | $0.40 |
| Scale | $199/mo | $0.25 |
| Business | $999/mo | $0.10 |

Looks cheap. The trap is in the free tier.

### What users actually report

> "misleading — it says $0.40/1,000 tweets in the description but in reality it's $40/1,000"
>
> "A 100x price increase is certainly a choice"
>
> "Destroys your budget if you're on the free Apify plan"

The free tier uses a ~100x per-item rate to discourage abuse. Your $5 free credit disappears fast.

**Author's repeated reply**:
> "The 100x price increase only applies to the free tier, it's meant to prevent abuse."
> "Clearly you haven't read the documentation."

It *is* in the README. Most people don't read it first.

### How to avoid it

- **To test: use "Try for free" in the web console.** Do not call via API.
- **To run for real: subscribe to Starter ($19) first**, then the rate drops to $0.40/1,000.
- **Calculate cost before running** (see section 3).

---

## 2. Other free-tier limits

| Limit | Value | Effect |
|---|---|---|
| Runs per month | 5 | Then you're blocked |
| Items per run | 10 | `maxItems=100` is ignored |
| API access | **Disabled** | Web console only |
| Minimum per query | 50 tweets | Queries below this aren't suitable |

**Typical reviews**:

> "doesn't seem to work, I set it to 100 max, and I get 10 each time."
>
> "Asked for 10 tweets from 2 accounts, keeps only giving me 10 tweets for ONE."
>
> "not usable on a free tier via API."

These are design decisions, not bugs. From the README: *"Free users can run the actor up to 5 times per month, with each run capped at a maximum of 10 items."*

---

## 3. Billing traps (the subtle one)

### What you are billed for

Billing is **per Dataset item**, not per valid tweet.

**The trap**: some items are placeholders such as `{ "noResults": true }`. They still count as items. They still cost money.

**Real reviews**:

> "set max results to 20, got a dataset with 1005 'results' and only 5 actual real results. Charged ~$0.40 for 1000 results."
>
> "gives only 16 results and shows 1005 results, all the others are undefined."
>
> "gives 0 results and still charges $0.40."

The author acknowledged that older versions returned 1,000 demo placeholder objects and said it was fixed. Users still report it.

### Quick cost math

| Scenario | Calculation | Cost |
|---|---|---|
| Starter + 1,000 real items | 1,000 × $0.40/1,000 | $0.40 |
| Starter + 1,005 items (5 real) | 1,005 × $0.40/1,000 | $0.40 |
| Free tier + 10 items | effective ~$40/1,000 | ~$0.40 |
| Free tier + $5 credit burned | — | $5 |

**Rule**: know your tier before you run. Calculate once at the paid rate.

---

## 4. Parameter gotchas

### `maxItems` is ignored on the free tier

README says the default is `Infinity`, but the free tier hard-caps at 10.

**Do not test batch behavior on the free tier.** Subscribe first.

### `sort` + `until` interaction

From the README:
> "We have recently noticed lower result counts especially when using `until` in queries — you can also try removing `until`."

**If results are thin**: switch `sort` to `Top`, drop `until`, retry.

### The 50-item minimum

The README is explicit: *"Each query must return at least 50 tweets."*

Below 50, use `Twitter Scraper Unlimited` (event-based pricing, no minimum).

### `customMapFunction` is not a filter

From the README:
> "Custom map function is for data transformation — not for filtering. Filtering items may result in automatic restrictions."

To get fewer results, tighten the query. Don't filter in the map function.

---

## 5. When to use a different Actor

The author's own README points to `Twitter Scraper Unlimited` for:

- Fetching a single tweet
- Scraping conversation threads / replies
- Queries likely to return fewer than 50 results
- Any use case needing flexibility without restrictions

This Actor is built for **large-scale extraction**. Small, single-item, or conversation use cases waste money here.

---

## 6. Quick start (paid users)

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_API_TOKEN>")

run_input = {
    "searchTerms": ["from:NASA"],
    "sort": "Latest",
    "maxItems": 1000,
}

run = client.actor("apidojo/tweet-scraper").call(run_input=run_input)

for item in client.dataset(run["defaultDatasetId"]).iterate_items():
    if item.get("noResults"):
        continue  # skip placeholder items
    print(item.get("text"))
```

That `if item.get("noResults"): continue` line matters. Without it, placeholder data pollutes your analysis and inflates your bill.

---

## 7. Who this is for

| Good fit | Bad fit |
|---|---|
| Researchers needing 100K+ tweets | People who need a few tweets |
| Teams with a paid Apify plan | Free-tier-only users |
| Users comfortable with Twitter search syntax | Beginners (try the Query Wizard first) |
| Those who tolerate occasional missing data | Anyone needing 100% complete coverage |

---

## 8. No Apify account yet?

Use this link to sign up — it supports the continued maintenance of this guide (we may earn a small commission at no cost to you):

<!-- REPLACE with your Apify Affiliate link after approval -->
> Link coming soon

You get **$5/month free credit**, no credit card required. Start in the web console, not via API.

---

## 9. Companion tools

- **Result cleaner** (in development): filters placeholder items, counts real results, and reports actual cost.

---

## Disclaimer

This guide is based on public information and real user reviews. It is not official documentation. Features, pricing, and limits may change — always check the Apify Store page before running anything.

Not affiliated with, endorsed by, or connected to API Dojo or Apify.

---

<!--
Pre-publish checklist:
- [ ] Replace affiliate link placeholder
- [ ] Verify $0.40/1,000 pricing still current
- [ ] Verify free tier limits (5 runs / 10 items)
- [ ] Remove this comment block
-->
