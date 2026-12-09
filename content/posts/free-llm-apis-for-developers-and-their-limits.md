---
title: "Free LLM APIs in 2026: Gemini, Groq and OpenRouter Limits"
description: "Which LLM APIs have a real free tier in December 2026, what the limits are, the privacy trade-off, and how to avoid surprises in prototypes."
category: "AI Tools"
date: 2026-12-06
updated: 2026-12-08
tags: [free-llm-api, gemini-api, groq, openrouter, free-ai, developer-tools]
---

Many LLM providers let you call a model for free. It is enough to learn, build a prototype or add a small feature to a project. It is not enough for a product with real traffic. This post explains what is on offer, what the limits mean, and what to watch for.

Numbers change often and different sites quote different figures, so I describe the shape of each limit and send you to the official page for exact values. *Last checked 6 December 2026.*

<figure style="max-width:315px;margin:1.5rem auto;text-align:center"><iframe width="315" height="560" src="https://www.youtube-nocookie.com/embed/OS5mbrB7sz8" title="Free LLM APIs: what to expect" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border:0;max-width:100%"></iframe><figcaption>Watch: Free LLM APIs: what to expect. <a href="https://www.youtube.com/@easiesttech6875">More on YouTube</a></figcaption></figure>

## The common providers

**Google AI Studio (Gemini API).** Google gives a free tier for its smaller and faster models, with limits per project that you can see in the console. Its terms say content sent on the free tier may be used to improve Google's products, so do not send private data.

**Groq.** Fast hosted open-weight models, with a free plan limited by requests per minute and per day, and by tokens per day. It is good when you want quick answers while experimenting.

**OpenRouter.** One API for many models. Models marked `:free` cost nothing but have low daily request caps. Adding a small amount of credit is reported to raise the cap, and those free models stay free.

**Mistral.** Its documentation now says Free mode includes no API usage. You can create a key, but model calls fail with a 402 error until you turn on pay-as-you-go with prepaid credits, or move to a plan that includes API usage.

## What the limits mean in practice

- **Requests per minute** stops you from looping too fast. Add a short wait between calls.
- **Requests or tokens per day** is the one that ends a project. Plan for what happens at the limit.
- **Model changes:** free models can be swapped or removed with little notice. Do not hard-code a single model name.
- **Queues:** free traffic can be slower at busy times.

## The privacy trade-off

Free tiers are sometimes paid for with your data. Before you send anything, ask whether the provider may train on it, and who can read it. Never send customer footage, faces, personal data or company secrets to a free API. For camera projects, keep video and identities on your own machine, and read [Privacy and Ethics in Camera Analytics](post:privacy-and-ethics-camera-analytics).

![Camera video goes to your own machine where YOLO runs; only counts and timestamps are sent on to a free LLM API.](img:free-llm-apis-keep-video-local.png "Send the numbers, keep the video.")

## Good uses for free tokens in computer vision

- Writing alert messages or daily summaries from counts and timestamps.
- Helping you debug code or explain an error.
- Labelling ideas, for example suggesting class names or checking a dataset description.
- Drafting documentation and README files.

Keep the detection itself local. A model like [YOLO](post:what-is-yolo) runs on your own computer for free and has no daily limit.

## Simple habits that save you

1. Keep keys out of your code. Use an environment variable, and never commit a key to GitHub.
2. Add retry and a clear message for rate-limit errors.
3. Make the provider a setting, so you can switch if one changes its terms.
4. Log how many calls you make each day.

## Summary

Free LLM APIs are a good place to learn and to prototype. Treat the limits as part of the design, keep private data off them, and expect the offer to change. For anything customers depend on, plan to pay for a plan with a written service level.

For Google's options specifically, see [AI Studio and the Gemini API](post:gemini-cli-and-ai-studio-free-for-coding); students should also check [what is free for them](post:free-ai-tools-for-students-what-is-actually-free).

Primary reference: [Mistral usage and rate limits](https://docs.mistral.ai/admin/billing-usage/usage-limits).
