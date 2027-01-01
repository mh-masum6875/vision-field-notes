---
title: "Gemini 4 Cache Writes Cost 1.25x From 12 January 2027"
description: "Google will charge for Gemini 4 prompt cache writes from 12 January 2027. Who pays more, who does not, and how to turn writes off."
category: "AI Tools"
date: 2026-12-12
tags: [news, gemini, llm-api, pricing, prompt-caching, developer-tools]
retired: true
---

From 12 January 2027, Gemini 4 models on the Gemini API will bill tokens written to the prompt cache at 1.25 times the normal input rate. Reading from the cache stays at 0.05 times, which is a 95% discount. If your requests reuse a long prefix soon afterwards, you still come out ahead. If every prompt is different, you pay up to 25% more on cacheable input unless you turn cache writes off.

*Last checked 12 December 2026.* Google announced this in the [Gemini API release notes](https://ai.google.dev/gemini-api/docs/changelog) on 11 December. The details are in the [context caching guide](https://ai.google.dev/gemini-api/docs/caching#gemini-4-caching-pricing-changes).

## What changes

Today, implicit caching is on by default, writes carry no surcharge and there is no storage fee. A cache hit is best effort: there is no guaranteed time that your prefix stays cached.

From 12 January:

- Cache writes on all Gemini 4 models cost 1.25 times your service tier's base input rate.
- Written content stays eligible for the 95% read discount for a default minimum of 5 minutes.
- Caching stays on unless you switch writes off in a request.
- Batch API jobs are not included for now.
- Gemini 3 and earlier models do not change.

So the trade is a more predictable discount in exchange for a fee on the first write.

## What it means in money

These are standard paid rates per million input tokens from the [pricing page](https://ai.google.dev/gemini-api/docs/pricing) on 12 December, in US dollars. The write column is my calculation: input price times 1.25.

| Model | Input | Cache write from 12 January | Cache read |
|---|---|---|---|
| Gemini 4 Hydrogen | $1.50 | $1.875 | $0.075 |
| Gemini 4 Neon | $3.00 | $3.75 | $0.15 |
| Gemini 4 Carbon | $4.00 | $5.00 | $0.20 |

Take a 100,000 token prefix on Neon, ignoring output and any new tokens in each request:

| Requests using the prefix in time | Without caching | With one write, then reads |
|---|---|---|
| 1 | $0.30 | $0.375 |
| 2 | $0.60 | $0.39 |
| 10 | $3.00 | $0.51 |

One reuse is enough to pay for the write. The loss only happens when nothing reads what you wrote.

The minimum for caching on Gemini 4 is 4,096 tokens, so short prompts sit below the line. Hydrogen also has a free tier on the pricing page, while Neon and Carbon do not.

## Who should care

**Chat, coding assistants and agent loops** resend the same history again and again. Google says these keep the discount, and the lifetime refreshes as the cache is used. You probably need to do nothing.

**One-off jobs** are the ones to check. Examples are summarising a different document in each call, or scoring unrelated inputs once.

**Image and video labelling scripts** need a closer look. A typical loop sends the same instructions with a different image each time. The instructions may be reused, but each new image is never read again. If you [pre-label data with a larger model](post:pseudo-labelling-with-a-larger-model), compare the usage numbers before and after the change. If the shared instructions are far below 4,096 tokens, there may be little to gain from caching at all.

## How to turn writes off

The guide shows a `cache_control` field for the Interactions API:

```python
interaction = client.interactions.create(
    model="gemini-4-neon",
    input="Summarize this unique document: ...",
    cache_control={"mode": "off"},
)
```

This stops new writes for that request. It can still read a prefix that is already cached. Google says you can add the field now and it takes effect when paid writes begin. It is not carried over between turns, so send it on every request where you want writes off.

## What to do before 12 January

1. Find where your code calls a `gemini-4` model. Also check for `gemini-4-argon`, which [starts routing to Carbon on 15 December](post:gemini-2-5-flash-pro-rerouted-what-to-change).
2. Split your calls into two groups: those that reuse a prefix within minutes and those that do not.
3. For the second group, add the opt out.
4. For the first group, keep the model, thinking level, tools and system instruction identical between calls, and put changing text such as timestamps at the end. The guide lists these as common causes of cache misses.
5. Watch `total_cached_tokens` in the response usage to see whether you get hits.

## What is still unclear

The opt out examples I found are for the Interactions API, so if you use `generateContent`, check the reference for your call before assuming the field works there. Google says Batch API support for the new caching model will come later, without a date. The notice covers the Gemini API, so if you use Gemini through Google Cloud, check that product's own pricing. Prices can differ by service tier and account and can change, so confirm them on the official page.

If you are trying to keep a student or hobby project at no cost, [the free LLM API post](post:free-llm-apis-for-developers-and-their-limits) covers free tiers and their limits.
