---
title: "Google's Free AI for Developers: AI Studio and Gemini API"
description: "Google's free AI options in late 2026: AI Studio and the Gemini API free tier with its limits and data terms, what happened to free Gemini CLI, Gemini Notebook, Cloud credit and the student offer."
category: "AI Tools"
date: 2026-12-08
updated: 2026-12-23
tags: [google-ai-studio, gemini-api, notebooklm, google-cloud, free-ai-tools, free-llm-api]
---

Google has many free AI offers, and pages about them mix up old and new facts. This post sorts them by what you can do, and gives the numbers that the official pages state. Where a page gives no number, I say so instead of guessing.

## 1. The Gemini app free plan

You can chat with Gemini for free with a Google account. Limits apply to the best models and to heavy features, and I did not find a fixed number to quote. Good for everyday questions, drafts and learning. For image generation, see [Nano Banana 3, free in the Gemini app and paid in the API](post:nano-banana-3-free-in-gemini-paid-in-the-api).

## 2. Google AI Studio and the Gemini API free tier

AI Studio is a web tool where you try models and get an API key. The Gemini API has an unpaid quota. Here is what Google's pages say.

**Which models are free.** Google's [pricing page](https://aistudio.google.com/docs/pricing) marks some models as free of charge for input and output, and others as paid only. Among the free ones are Gemini 3.8 Flash, Gemini 3.6 Flash, Gemini 3.5 Flash-Lite, Gemini 3.1 Flash-Lite, Gemini 3 Flash Preview and Gemini 2.5 Flash-Lite. Paid only, with no free tier, include Gemini 3.1 Pro Preview and the Nano Banana image models. I read the first 100,000 characters of that long page, so a model near the end may be missing from my list. Check the page for the model you want.

**How limits work.** The [rate limits page](https://aistudio.google.com/docs/rate-limits) says limits are measured in requests per minute (RPM), input tokens per minute (TPM) and requests per day (RPD). Going over any one of them gives an error. Limits apply per project, not per API key, so making a second key in the same project does not give you more. Daily request quotas reset at midnight Pacific time.

**Numbers.** The page lists exact free-tier figures for only some models, for example:

| Model | RPM | TPM | RPD |
|---|---|---|---|
| Gemini Decision 1 | 200 | 50,000 | 10,000 |
| Gemini Decision 2 | 200 | 50,000 | 10,000 |
| Gemini Transcribe 1 | 30 | 100,000 | 300 |
| Gemini Live 1 | 5 | 65,000 | 20 |

For other models the page does not list numbers. It points you to your own limits page at aistudio.google.com/rate-limit, so look there for the model you use.

**When you hit a limit.** Requests fail with a rate limit error, which appears as HTTP 429 `RESOURCE_EXHAUSTED` for some models. Google's suggested fixes are to wait and retry, send requests less often, or use smaller contexts and shorter outputs. To go past the free tier, the page says Tier 1 needs billing set up and a minimum prepay purchase, usually $5.

**The data trade-off.** The [Gemini API terms](https://aistudio.google.com/docs/terms) treat unpaid use differently from paid use. For unpaid services, Google uses the content you submit to improve its products, and human reviewers may read it. Google disconnects it from your account, API key and Cloud project first, and advises not to submit sensitive, confidential or personal information. Paid use, meaning a Cloud project with an active billing account, is not used to improve products. For users in the EEA, Switzerland and the UK, the terms say API clients made available to users there must use paid services only. So do not send private customer footage or personal data through the free tier. See [Free LLM APIs for Developers](post:free-llm-apis-for-developers-and-their-limits) for how this compares with other providers.

Model names move fast. If your code names an old model and starts failing, read [Gemini 2.5 Flash and Pro rerouted](post:gemini-2-5-flash-pro-rerouted-what-to-change).

## 3. What happened to free Gemini CLI

Many older guides say Gemini CLI is free with a personal Google login. That is no longer true. Google's [announcement](https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/) says that on 18 June 2026 Gemini CLI and the Gemini Code Assist IDE extensions stopped serving Google AI Pro and Ultra subscribers and individuals using Gemini Code Assist for free. Customers with a Gemini Code Assist Standard or Enterprise licence keep access. Antigravity CLI became available to everyone on 19 May 2026, but the announcement does not say whether it has a free tier or what it costs.

The [Gemini CLI repository](https://github.com/google-gemini/gemini-cli) repeats this. It lists three ways to sign in: Google login (for a paid Code Assist licence from an organisation), a Gemini API key from AI Studio, or Vertex AI. It gives no free request numbers. Google's announcement says Gemini CLI stays available with paid API keys, and does not say whether free keys will keep working. I could not confirm that either way, so test with your key before you build a workflow on it.

If you want a free coding assistant today, check Antigravity CLI's own pricing page, and see [Free AI Tools for Students](post:free-ai-tools-for-students-what-is-actually-free).

## 4. Gemini Notebook (formerly NotebookLM)

Gemini Notebook lets you add your own documents and ask questions about them. Google's [announcement](https://blog.google/innovation-and-ai/products/gemini-notebook/notebooklm-gemini-notebook/) says NotebookLM was renamed Gemini Notebook, and that it remains a standalone product. I found free-plan limits only on third-party pages, not on a Google page I could read, so I will not quote them. Check the plans page inside the product.

## 5. New Google Cloud accounts

Google's [free trial page](https://docs.cloud.google.com/free/docs/free-cloud-features) says new customers get a $300 Welcome credit to spend over 90 days. Points that surprise people:

- You must provide a credit card or other valid payment method. Google places a temporary hold of $0.00 to $1.00, which is not a charge.
- You must never have been a paying customer of Google Cloud, Maps Platform or Firebase, and you get one credit per customer.
- The credit cannot pay for Gemini API costs in AI Studio, or for Antigravity.
- If you sign up or upgrade on or after 16 November 2026, it also cannot pay for the Gemini platform (formerly Vertex AI).
- If you do not upgrade, resources stop when the credit is used or 90 days pass. You have a 30-day grace period before they are permanently deleted.

Set a budget alert and delete what you do not use. For GPU options that fit a student budget, see [Cloud GPUs for Training Compared](post:cloud-gpus-for-training-compared).

## 6. The student offer

Google's [student offer post](https://blog.google/innovation-and-ai/products/gemini-app/student-offer-google-ai/) says eligible US college students can get one year of Google AI Pro free, and that it can be redeemed until 31 December 2026. Outside the US, eligible students get a year of Google AI Plus instead. Coverage I read says you verify with SheerID and must add a payment method, that AI Pro charges $19.99 a month after the free year unless you cancel, and that eligibility is checked each year. I could not open Google's support page for those details, so confirm them on the claim page before you sign up. With 31 December close, do not leave it to the last day.

## What to check first

- Which account you are signed in with. A work or school account can have different rules.
- Whether the offer works in your country.
- Whether a payment method is required.
- The renewal date.
- Whether you are sending any private data through an unpaid service.

## Do not trust "unlimited"

Posts that promise unlimited or billions of free tokens are usually adding up many small free tiers, or counting a promotion that has ended. See [Billions of Free Tokens: What Is Real](post:billions-of-free-tokens-what-is-real). Use free tiers for learning, and expect limits.

*Last checked: 23 December 2026.*

Primary references: [Gemini API rate limits](https://aistudio.google.com/docs/rate-limits), [Gemini API terms](https://aistudio.google.com/docs/terms) and [Google Cloud free program](https://docs.cloud.google.com/free/docs/free-cloud-features).
