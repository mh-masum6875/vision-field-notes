---
title: "Free LLM APIs in 2026: Gemini, Groq and OpenRouter Limits"
description: "Which LLM APIs have a real free tier in December 2026, what the limits are, the privacy trade-off, what happens at the limit, and how to avoid surprises in prototypes."
category: "AI Tools"
date: 2026-12-06
updated: 2026-12-23
tags: [free-llm-api, gemini-api, groq, openrouter, free-ai, developer-tools]
retired: true
---

Many LLM providers let you call a model for free. It is enough to learn, build a prototype or add a small feature to a project. It is not enough for a product with real traffic. This post explains what is on offer, what the limits mean, and what to do when you hit them.

Numbers change often and different sites quote different figures, so the figures below come from each provider's own documentation, linked in each section. Model lists and limits move quickly, so look at the live page before you plan around a number. Model IDs change too; see [GPT-5 and o3 shutting down in the API](post:gpt-5-and-o3-shut-down-what-to-change) for a recent example.

<figure style="max-width:315px;margin:1.5rem auto;text-align:center"><iframe width="315" height="560" src="https://www.youtube-nocookie.com/embed/OS5mbrB7sz8" title="Free LLM APIs: what to expect" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border:0;max-width:100%"></iframe><figcaption>Watch: Free LLM APIs: what to expect. <a href="https://www.youtube.com/@easiesttech6875">More on YouTube</a></figcaption></figure>

## At a glance

| Provider | Free access | Main limits | Data note |
|---|---|---|---|
| Google AI Studio (Gemini API) | Free tier on selected models | RPM, TPM and RPD per project, per model | Free tier content may be used to improve Google's products |
| Groq | Developer plan base limits | Per model: RPM, RPD, TPM, TPD | Check Groq's own terms |
| OpenRouter | Models with `:free` in the ID | 20 requests/min; 50/day, or 1,000/day after buying 10 credits | Depends on the underlying provider |
| Mistral | None for the API in Free mode | API calls fail with 402 | Check Mistral's terms |

## Google AI Studio (Gemini API)

The [Gemini API pricing page](https://aistudio.google.com/docs/pricing) marks which models are "Free of charge" on the free tier, and which are "Not available" there. At the time of checking, some smaller Flash and Flash-Lite models had a free tier, while some Pro and image models did not. The page also describes the free tier as "Content used to improve our products" and the paid tier as content not used to improve them. So do not send private data on the free tier. For a pricing change that affects Gemini 4 prompt caching, see [Gemini 4 cache write charges from January 2027](post:gemini-4-cache-write-charge-january-2027).

The [rate limit docs](https://aistudio.google.com/docs/rate-limits) explain how limits work:

- Usage is measured as requests per minute (RPM), input tokens per minute (TPM) and requests per day (RPD). Going over any one of them triggers an error, even if the others are fine.
- Limits are applied per project, not per API key. Making a second key does not give you more.
- Daily limits reset at midnight Pacific time.
- Built-in tools have their own limits. For example, Grounding with Google Search on Gemini 3 and newer models defaults to 1,500 requests per day per project.
- The per-model numbers differ by tier and are listed in tables on that page. Your live limits for your own project are shown in AI Studio.

The same page describes paid tiers. Tier 1 needs billing set up and, for prepay, a minimum purchase that is usually $5. Upgrades to higher tiers are automatic once you meet the criteria. If you go over a spend-based limit you get a `429 RESOURCE_EXHAUSTED` error. The page also says published limits are "not guaranteed and actual capacity may vary".

For using Google's tools while you code, see [AI Studio and the Gemini API](post:gemini-cli-and-ai-studio-free-for-coding).

## Groq

Groq's [rate limit page](https://console.groq.com/docs/rate-limits) lists limits per model, using RPM, RPD, TPM and TPD, and applies them per organization. Hitting any one of them throttles you. Cached tokens do not count. The table on the page, headed Free Plan Limits, has these example rows:

| Model | RPM | RPD | TPM | TPD |
|---|---|---|---|---|
| openai/gpt-oss-120b | 10 | 100 | 8K | 200K |
| openai/gpt-oss-20b | 10 | 100 | 8K | 200K |
| whisper-large-v3 | 10 | 100 | not listed | not listed |

Whisper models use audio-seconds limits instead of tokens. The page's own text says these are the base limits for the Developer plan and tells you to check your organization's limits page for exact values, so treat the table as a guide and not a promise.

When you exceed a limit you get `429 Too Many Requests`. A `retry-after` header (in seconds) is sent only with a 429. Other `x-ratelimit-*` headers show your remaining requests and tokens, and are always included.

## OpenRouter

OpenRouter gives one API for many models. Models with `:free` at the end of the ID cost nothing. The [limits page](https://openrouter.ai/docs/api-reference/limits) says:

- 20 requests per minute on free models, whatever your credits.
- 50 requests per day if you have bought fewer than 10 credits, or 1,000 per day if you have bought at least 10.
- A negative credit balance can cause `402` errors, even on free models. Adding credit to get above zero fixes it.
- Free-model limit errors come back as `429` with `"error_type": "rate_limit_exceeded"`. The docs recommend exponential backoff and honouring `Retry-After` when present.
- `GET /api/v1/key` returns your `free_model_daily_requests` with used, limit and remaining for the current UTC day.

So the free models stay free, but the daily cap is low until you add credit. OpenRouter's [data collection page](https://openrouter.ai/docs/guides/privacy/data-collection) says OpenRouter does not store prompts and responses unless you opt in, and that it documents which providers may capture data for training. It does not say anything specific about free models, so check the provider listed for the model you pick.

## Mistral

Mistral's [usage limits page](https://docs.mistral.ai/admin/billing-usage/usage-limits) says Free mode includes a monthly allowance for its chat products, "but no API usage". You can create an API key, but model requests with it fail with HTTP 402 (code 2314) until you turn on pay-as-you-go with prepaid credits or move to a plan that includes API usage. It does not state rate limits for Free mode.

## What happens when you hit the limit

- **Per-minute limit:** you get a 429 and can try again shortly. Wait and retry.
- **Per-day limit:** you are out until the reset. Gemini resets at midnight Pacific, OpenRouter's counter uses the UTC day, and I could not find a stated reset time for Groq's daily limit.
- **No paid access at all (Mistral Free):** you get a 402 until you add credit.
- **Model removed or renamed:** free models can change with little notice. Do not hard-code a single model name.

A small retry helper makes prototypes much calmer. This one uses `requests` and the OpenRouter chat endpoint, which accepts an OpenAI-style request body. Put the model ID in a setting:

```python
import os
import time

import requests

API_URL = "https://openrouter.ai/api/v1/chat/completions"


def ask(prompt, model, retries=4):
    headers = {"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"}
    body = {"model": model, "messages": [{"role": "user", "content": prompt}]}
    delay = 2
    for _ in range(retries):
        r = requests.post(API_URL, headers=headers, json=body, timeout=60)
        if r.status_code == 429:
            wait = float(r.headers.get("Retry-After", delay))
            time.sleep(wait)
            delay *= 2
            continue
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
    raise RuntimeError("Still rate limited after retries")
```

If you are hitting a per-day cap, retrying will not help. Stop and tell the user.

## The privacy trade-off

Free tiers are sometimes paid for with your data. Before you send anything, ask whether the provider may train on it, and who can read it. Google's own pricing page says free-tier content may be used to improve its products. Never send customer footage, faces, personal data or company secrets to a free API. For camera projects, keep video and identities on your own machine, and read [Privacy and Ethics in Camera Analytics](post:privacy-and-ethics-camera-analytics).

![Camera video goes to your own machine where YOLO runs; only counts and timestamps are sent on to a free LLM API.](img:free-llm-apis-keep-video-local.png "Send the numbers, keep the video.")

## Good uses for free tokens in computer vision

- Writing alert messages or daily summaries from counts and timestamps.
- Helping you debug code or explain an error.
- Labelling ideas, for example suggesting class names or checking a dataset description.
- Drafting documentation and README files.

Keep the detection itself local. A model like [YOLO](post:what-is-yolo) runs on your own computer for free and has no daily limit.

## Simple habits that save you

1. Keep keys out of your code. Use an environment variable, and never commit a key to GitHub.
2. Add retry with backoff and a clear message for rate-limit errors.
3. Make the provider and model a setting, so you can switch if one changes its terms.
4. Log how many calls you make each day, so you know how close you are to the cap.
5. Cache answers for repeated prompts.

## Summary

Free LLM APIs are a good place to learn and to prototype. Treat the limits as part of the design, keep private data off them, and expect the offer to change. For anything customers depend on, plan to pay for a plan with a written service level. Students should also check [what is actually free for them](post:free-ai-tools-for-students-what-is-actually-free), and [billions of free tokens: what is real](post:billions-of-free-tokens-what-is-real) looks at the headline claims.

*Last checked: 23 December 2026.*
