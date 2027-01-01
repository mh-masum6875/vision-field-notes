---
title: "GPT-5 and o3 Shut Down in the API: What to Change"
description: "OpenAI shut down GPT-5 and o3 model IDs on 11 December 2026. Replacements, new prices, parameters that break, and the next deadlines."
category: "AI Tools"
date: 2026-12-13
tags: [news, openai, llm-api, migration, developer-tools]
retired: true
---

If your code calls `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `gpt-5-pro`, `o3` or `o3-pro` on the OpenAI API, it needs a new model ID. OpenAI's shutdown date for those IDs and their dated snapshots was 11 December 2026, and a shut down model no longer accepts requests through the standard API. Changing the name is only the first step, because prices and some parameters differ.

*Last checked 13 December 2026.* The dates and replacements come from OpenAI's [deprecations page](https://developers.openai.com/api/docs/deprecations). The notice was given on 11 June 2026.

## The replacement for each model

| Shut down | Recommended replacement |
|---|---|
| `gpt-5`, `gpt-5-2025-08-07` | `gpt-6.2-sol` |
| `gpt-5-mini`, `gpt-5-mini-2025-08-07` | `gpt-6.1-terra` |
| `gpt-5-nano`, `gpt-5-nano-2025-08-07` | `gpt-6-luna` |
| `gpt-5-pro`, `gpt-5-pro-2025-10-06` | `gpt-6.2-sol` with `reasoning.mode: pro` |
| `o3`, `o3-2025-04-16` | `gpt-6.2-sol` |
| `o3-pro`, `o3-pro-2025-06-10` | `gpt-6.2-sol` with `reasoning.mode: pro` |

The `pro` mode is for the Responses API. Fine-tuned versions of a listed model shut down on the same schedule as the base model.

OpenAI says some customers may be able to arrange dedicated capacity for continued access after a shutdown, through its sales team. For most projects that is not a realistic route.

## What it costs now

Standard list prices per million tokens for short requests, from the model pages:

| Old model | Input / output | Replacement | Input / output |
|---|---|---|---|
| `gpt-5` | $1.25 / $10 | `gpt-6.2-sol` | $2 / $10 |
| `gpt-5-mini` | $0.25 / $2 | `gpt-6.1-terra` | $1 / $5 |
| `gpt-5-nano` | $0.05 / $0.40 | `gpt-6-luna` | $0.10 / $0.50 |
| `o3` | $2 / $8 | `gpt-6.2-sol` | $2 / $10 |

The mini tier is the one to watch. Moving from `gpt-5-mini` to `gpt-6.1-terra` makes input four times the price and output two and a half times. If `gpt-5-mini` was your cheap workhorse, try `gpt-6-luna` on the same tasks too, at $0.10 and $0.50. It is not the official replacement, so check the quality yourself.

Two other billing points. Cache writes are now charged on these models ($2.50 per million tokens on Sol, $1.25 on Terra, $0.125 on Luna, at 30 minutes of retention). And requests above 272,000 input tokens cost twice as much for input and cache, and 1.5 times for output. Check the [pricing page](https://developers.openai.com/api/docs/pricing) before you budget.

## Parameters that can break a request

OpenAI's migration notes for [Sol](https://developers.openai.com/api/docs/guides/latest-model/gpt-6.2-astra) and for [Terra and Luna](https://developers.openai.com/api/docs/guides/latest-model/gpt-6-astra) list these.

- **Reasoning effort.** `gpt-6.2-sol` rejects `none`. If you used `none` or `minimal`, move to `low` on Sol. Terra and Luna accept `none`; replace `minimal` with `low`.
- **Tool calling.** On Sol and Terra, tools need the Responses API. Chat Completions still works for plain requests. Luna allows function calling in Chat Completions only with `reasoning_effort: "none"`.
- **Sampling settings.** Remove `temperature`, `top_p` and the logprobs options for Sol. For Terra and Luna, remove them whenever reasoning effort is not `none`.
- **Prompt caching.** Replace `prompt_cache_retention` with `prompt_cache_options.ttl` set to `"30m"`.

Function calling code written for Chat Completions is the largest job here. Read the Responses migration guide linked from those pages before you estimate the work.

## What to do today

1. Search your code, environment files and CI settings for `gpt-5"`, `gpt-5-` and `o3`. Defaults hidden in config files are easy to miss. Model IDs such as `gpt-5.1` are different models with their own dates.
2. Check what your libraries and agent tools call by default.
3. Change the model ID in a branch, fix the parameters, then run the same test inputs and compare output, latency and cost.
4. Add a check so this does not surprise you again. OpenAI suggests reading the `shutdown_date` field from the models endpoint in CI.

If you have no saved outputs from the old model, compare the new one against what your application actually needs, such as valid JSON or a correct label.

## The next deadlines

- **15 December 2026:** self-serve fine-tuning ends. No new jobs, the dashboard tab goes away, and job history can no longer be read through the API. Save job records, metrics and result files before then. Existing fine-tuned models keep working until their base model is retired.
- **14 January 2027:** `gpt-4o`, `gpt-4o-mini`, `gpt-4.1` and `gpt-4.1-mini` shut down, with `gpt-6-luna` as the listed replacement.
- **1 April 2027:** `gpt-5.1`, `gpt-5.3-codex` and `gpt-5.4-nano` follow.

## What is still unclear

The sources do not say what error text a request to a removed ID returns, and I have not tested it. The page covers the API only. It says a retirement notice for ChatGPT or Codex does not set an API date, and the reverse is worth remembering too.

Google did something similar this month, but by rerouting requests instead of refusing them: see [Gemini 2.5 Flash and Pro are rerouted](post:gemini-2-5-flash-pro-rerouted-what-to-change). If the new prices push you to look around, compare [free LLM API limits](post:free-llm-apis-for-developers-and-their-limits), and read about [Gemini 4 cache write charges](post:gemini-4-cache-write-charge-january-2027) before you assume caching is cheap elsewhere.
