---
title: "Gemini 2.5 Flash and Pro Are Rerouted: What to Change"
description: "Since 1 December 2026, Gemini API calls to 2.5 Flash and 2.5 Pro go to newer models. What can break, what it costs and what to edit."
category: "AI Tools"
date: 2026-12-08
tags: [news, gemini, llm-api, migration, developer-tools]
retired: true
---

If your code still calls `gemini-2.5-flash` or `gemini-2.5-pro` on the Gemini API, you are no longer getting those models. Since 1 December 2026, Google routes `gemini-2.5-flash` to `gemini-3.5-flash-lite` and `gemini-2.5-pro` to `gemini-3.8-flash`, and bills the request at the new model's rate. Change the model string yourself, then check the parameters and the output.

*Last checked 8 December 2026.* Google's [release notes](https://ai.google.dev/gemini-api/docs/changelog) and [deprecations page](https://ai.google.dev/gemini-api/docs/deprecations) are the source for the dates here.

## What changed

| You call | You now get | Date |
|---|---|---|
| `gemini-2.5-flash` | `gemini-3.5-flash-lite` | 1 December 2026 |
| `gemini-2.5-pro` | `gemini-3.8-flash` | 1 December 2026 |
| `gemini-4-argon` | `gemini-4-carbon` | 15 December 2026 |

`gemini-2.5-flash-lite` is not part of this change. The release notes say it stays available.

The risk with automatic routing is that nothing may look wrong. A request that worked in November can still return an answer, from a different model, with different wording, length and behaviour. If you built a prompt around one model and parse its reply with code, test it again.

Note also that the Pro replacement is a Flash model and the Flash replacement is a Flash-Lite model. Do not assume the result is as good for your task, or that it is worse. Measure it. OpenAI retired model IDs as well; see [GPT-5 and o3 shut down in the API](post:gpt-5-and-o3-shut-down-what-to-change).

## What can break

Google's migration guides for [3.8 Flash](https://ai.google.dev/gemini-api/docs/whats-new-gemini-3.8) and [3.5 Flash-Lite](https://ai.google.dev/gemini-api/docs/whats-new-gemini-3.6) list these differences.

- **`temperature`, `top_p` and `top_k` are deprecated.** The API ignores them now and says later model generations will return an error. If you relied on `temperature: 0` for stable output, that setting no longer does anything. Put your rules in the system instruction instead.
- **Prefilled model turns are rejected.** If the last turn in your request is a `model` turn, the API returns a 400 error. This was a common trick to force JSON output. Use structured outputs instead.
- **`thinking_budget` is replaced by `thinking_level`.**
- **`candidate_count` is not supported** on Gemini 3 and later.
- **Function calling has stricter rules.** With the `generateContent` API, every function response needs its `call_id` and `name`.

The thinking defaults differ between the two replacements. Gemini 3.5 Flash-Lite defaults to `minimal`, which Google suggests keeping for high volume extraction and classification. For agents that call tools over several steps, it suggests `medium` or `high`. Gemini 3.8 Flash does not support `minimal` at all. Its default is `medium`, with `low` and `high` as the other choices.

## What it costs

These are the standard paid rates per million tokens from Google's [pricing page](https://ai.google.dev/gemini-api/docs/pricing), in US dollars.

| Model | Input | Output, including thinking |
|---|---|---|
| Gemini 3.5 Flash-Lite | $0.30 | $2.50 |
| Gemini 3.8 Flash, to 31 December 2026 | $0.75 | $3.75 |
| Gemini 3.8 Flash, from 1 January 2027 | $1.50 | $7.50 |

If you were on 2.5 Pro, look at the third row. Your budget for January should use that price, not the December one, because it doubles.

The pricing page lists a free tier for both replacement models. Free tier content is marked as used to improve Google's products, so do not send private footage, customer data or anything you cannot share. Rate limits and terms can differ by account and country, so confirm yours in AI Studio. [Free LLM APIs in 2026](post:free-llm-apis-for-developers-and-their-limits) covers that trade-off in more detail.

## What to do now

1. Search your code, config files and environment variables for `gemini-2.5-flash`, `gemini-2.5-pro` and `gemini-4-argon`. Check notebooks and scheduled jobs too.
2. Replace the model string with the new one, so your code says what actually runs.
3. Remove the sampling parameters and any prefilled model turn. Replace `thinking_budget`.
4. Run a fixed set of real inputs and compare the results with saved outputs from before 1 December, if you have them. The idea is the same as in [Regression Tests for a Vision Pipeline](post:regression-tests-for-vision-pipelines).
5. Watch output token counts and latency for a few days.

If you use Gemini to pre-label images or to check detector results, treat this as a model change in your data pipeline. Note the date and model name with each batch of labels, so you can tell old and new labels apart later. [Pseudo-Labelling with a Larger Model](post:pseudo-labelling-with-a-larger-model) explains why that review step matters.

## Two more dates this month

**15 December.** `gemini-4-argon` starts routing to `gemini-4-carbon`. Google says the API schema, rate limits and standard rates match, but Carbon can spend more thinking tokens on complex tasks. That can raise cost and latency, so check `max_output_tokens` and client timeouts.

**18 December.** The deprecations page gives this as the shutdown date for `gemini-3.1-flash-tts-preview`, `gemini-2.5-flash-preview-tts` and `gemini-2.5-pro-preview-tts`. The suggested replacements are `gemini-3.8-flash-tts` and `gemini-3.8-flash-lite-tts`. This is a shutdown, not a listed reroute, so update before then.

## What is still unclear

The release notes do not say how long the automatic routing will stay in place. I would not plan around it. These notices are for the Gemini Developer API. Vertex AI documents its model lifecycle separately, so check its own pages if you call Gemini through Google Cloud. A [news report from Emergent](https://emergent.sh/news/gemini-2-5-pro-flash-retired-rerouted-gemini) summarises the same change if you want a second reading.

For other Google options without a bill, see [Google's Free AI for Developers](post:gemini-cli-and-ai-studio-free-for-coding).
