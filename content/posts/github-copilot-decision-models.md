---
title: "GitHub Copilot Decision Models: What They Are and How to Use Them"
description: "Copilot now has decision models on all plans. They return probabilities, not chat replies. How to call them and what is still unknown."
category: "AI Tools"
date: 2026-12-13
tags: [news, github-copilot, decision-model, developer-tools, students, llm-api]
retired: true
---

GitHub added decision models to Copilot on 12 December 2026, in public preview, on all Copilot plans. A decision model does not chat. You give it some text and a question with a fixed kind of answer, and it returns that answer with probabilities. You can only call them from code or from the command line. They do not show up in the model picker.

*Last checked 13 December 2026.* The source for the Copilot side is [GitHub's announcement](https://github.blog/changelog/2026-12-12-decision-models-in-github-copilot-cli-and-sdk/).

## What changed

GitHub describes three kinds of question:

- **Yes or no.** Does this issue need escalation?
- **Multiple choice.** Which of these workflows should handle it?
- **Scoring.** How good is this output against a rubric?

There are two ways in:

- **Copilot SDK.** A call named `decisions.ask` takes up to 32 structured questions over one shared context. `models.list` shows which decision models you can use, and GitHub names `gpt-6-luna-decisions` and `microsoft-decision-1-1`.
- **Copilot CLI.** Run `copilot -p` with the `--decision` option and pipe the context in on standard input. The command line version covers yes or no and multiple choice. It returns short text or JSON lines that a script can read.

The announcement does not print a full command example, so I am not going to guess the exact syntax. Check the help text of your installed Copilot CLI, and update it if the option is missing.

## Why you might care

Scripts often need a small judgment: label this issue, pick this route, is this log line worth waking someone for. The usual approach is to ask a chat model, get a sentence back and parse it. That breaks when the wording changes. A decision model removes the parsing step, because the answer is already one of your options.

The probability is the other useful part. You can act on confident answers and send the rest to a person. Do not assume that 0.9 means right nine times out of ten on your data. Test it on examples you have labelled yourself, then pick the threshold. The same warning applies to object detectors, which I explain in [why detector confidence is not a probability](post:detector-confidence-is-not-a-probability).

## What students get

GitHub's wording is "all GitHub Copilot plans", so it does not single out Copilot Student, and it does not exclude it. If you have the plan, `models.list` or one small CLI call will tell you whether your account has access. If you do not have it yet, start with my [Copilot Student setup guide](post:github-copilot-student-free-setup-and-tips).

## What it costs

This is the gap. GitHub's announcement gives no price for decision calls, no rate limit and no context size. It does not say how they count against your plan's allowance. Watch your usage page after your first test run, before you put a call inside a loop.

You can also skip Copilot and call the underlying kind of service directly. OpenAI's [Decisions API](https://developers.openai.com/api/docs/guides/decisions) became generally available in October with `gpt-6-luna`. Its guide lists uncached input at $0.10 per million tokens and no charge for output, with extra charges in some cases such as regional processing. It accepts images as well as text and JSON, and up to 400 questions per request. Those are OpenAI's API terms. They do not tell you what a Copilot call costs or what it accepts.

Microsoft announced [Microsoft-Decision-1](https://commandline.microsoft.com/microsoft-decision-1-model-foundry/) in October and says version 1.1 is now generally available in Microsoft Foundry. Its speed and accuracy comparisons are Microsoft's own, so treat them as claims until you have tried your task.

Prices and access can differ by country and account. Confirm on the official pages.

## Does this help with camera analytics?

Not as a detector. A decision model draws no boxes and does not track anything. It could sit after your detector and rules, on the rare frame that needs a second look: is this door blocked by an object, or is a person standing in it?

Copilot's announcement talks about agent and automation workflows and says nothing about images. For pictures, the OpenAI API documents image input. If you want to run something on your own hardware, I wrote about [LightDecision-1](post:lightdecision-1-open-weight-decision-model), an open-weight model that scores written options against an image or video frame.

## What to do now

1. Pick one small judgment your scripts already make, such as issue labelling.
2. Write 50 real examples with the correct answers.
3. Run them through a decision model and count the mistakes, especially the confident ones.
4. Compare with the simple method you use today. A keyword rule is free and sometimes enough.
5. Check what the test used from your allowance before you automate it.

If you want free options for experiments, see my list of [free LLM APIs and their limits](post:free-llm-apis-for-developers-and-their-limits).

## Still unclear

GitHub has not said how long the preview will last, what each call costs, what the limits are, whether images are accepted through Copilot, or how the two named models differ. It is a preview, so names and options may change.
