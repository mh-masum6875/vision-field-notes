---
title: "GitHub Codespaces for Students: Free Cloud Coding for AI Projects"
description: "What GitHub Codespaces is, the monthly free quota in numbers, what happens when it runs out, and how to run a YOLO or OpenCV project in the browser when your laptop is too weak."
category: "AI Tools"
date: 2026-12-09
updated: 2026-12-23
tags: [github-codespaces, github-student-pack, cloud-ide, free-ai-tools, students, python]
---

Codespaces gives you a code editor in your browser with a real Linux machine behind it. You open a repository, wait a minute, and you are coding with the tools installed. The [Student Developer Pack offers page](https://education.github.com/pack/offers) lists "Free Pro level access to Codespaces to use anywhere in your account." It does not say how long that lasts, so check your benefits at github.com/settings/education/benefits.

<figure style="max-width:315px;margin:1.5rem auto;text-align:center"><iframe width="315" height="560" src="https://www.youtube-nocookie.com/embed/aW6hxWYM6cw" title="Code in your browser with Codespaces" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border:0;max-width:100%"></iframe><figcaption>Watch: Code in your browser with Codespaces. <a href="https://www.youtube.com/@easiesttech6875">More on YouTube</a></figcaption></figure>

## The monthly allowance, in numbers

GitHub's [Codespaces billing page](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces) gives personal accounts a monthly quota of free compute and storage:

| Plan | Storage per month | Compute per month |
|---|---|---|
| GitHub Free | 15 GB-month | 120 hours |
| GitHub Pro | 20 GB-month | 180 hours |

Organization and enterprise plans get no free quota on that page. The pack gives you Pro-level access, so the Pro row is the one that should apply to you. Check your own billing page to see what your account actually shows.

The machine size changes how fast the compute quota drains. The same page lists machines with 2, 4, 8, 16 or 32 cores, and each has a usage multiplier equal to its core count. It does not spell out the maths, but reading the multiplier literally, an hour on a 2-core machine uses 2 units and an hour on an 8-core machine uses 8. On that reading, 180 units gives about 90 hours on a 2-core machine, and only about 22 hours on an 8-core one. This is my reading of the table, not a sentence GitHub states, so treat it as an estimate.

## What happens when the quota runs out

From the same billing page:

- With no valid payment method on file, usage is blocked once the quota is gone.
- With a payment method, extra usage is billed to your personal account. The page lists $0.18 per hour for a 2-core machine, and storage at $0.07 per GB-month.
- When quota or budget is used up you cannot create or resume billable codespaces, but you can still export your work to a new branch.
- GitHub sends email alerts at 90% and 100% of included usage.
- You can wait for the monthly reset, or set a budget to cap spending if you add a card.

If you do not want any charge, the safest setup is to keep no payment method that Codespaces could bill. Decide that on purpose.

## Why it helps

- Your laptop can be slow, old or a tablet and it still works.
- Everyone gets the same setup, so "it works on my machine" goes away.
- You can try a project in minutes without installing Python packages on your own computer. If you would rather keep a local setup, see [Python Environment for Computer Vision](post:python-environment-for-computer-vision).

## Start one

1. Make sure you are verified for the [Student Developer Pack](post:github-student-developer-pack-what-you-actually-get).
2. Open any repository, press the green Code button, choose the Codespaces tab, then create.
3. Open the terminal and run `pip install ultralytics opencv-python-headless`.
4. Upload a short test clip and run detection on it. See [YOLO Object Detection in Python](post:yolo-object-detection-in-python-beginner-tutorial).

## Timeouts and automatic deletion

These come from GitHub's docs on [timeouts](https://docs.github.com/en/codespaces/setting-your-user-preferences/setting-your-timeout-period-for-github-codespaces) and [deleting codespaces](https://docs.github.com/en/codespaces/developing-in-a-codespace/deleting-a-codespace):

- A codespace stops after 30 minutes of inactivity by default. You can set the idle timeout between 5 and 240 minutes in Settings, then Codespaces. The change only applies to codespaces you create afterwards.
- Separately, a codespace has a 12-hour maximum lifetime, whatever your idle setting.
- A stopped, inactive codespace is deleted automatically after its retention period, 30 days by default. The period is set when the codespace is created and does not change.
- To delete one yourself, use github.com/codespaces, or run `gh codespace delete` (with `--all`, `--repo` or `--days` for bulk deletion).

Commit and push anything you care about before you walk away. Unpushed work in a deleted codespace is gone.

## What it is good and bad at

Good: editing code, small experiments, running scripts on short clips, following tutorials, working on a README or website.

Not good: training a large model. I could not find a GPU machine type in the billing page's list, which only shows core counts, so do not plan on one. A long training run would also use your hours fast, especially on a bigger machine. For training, see [Train on Google Colab](post:train-on-google-colab) or [Train YOLO Without an NVIDIA GPU](post:train-yolo-without-an-nvidia-gpu), and bring the weights back to your repo.

## Common failure points

- **Create button blocked or greyed:** you may be out of quota with no payment method. Check the billing page, then wait for the reset or export your work to a branch.
- **Repository not in the list:** Codespaces works from a repository, so create or fork one first.
- **Surprise usage:** a bigger machine type drains the quota faster. Pick the smallest machine that runs your code.
- **Storage creeping up:** storage counts against the monthly GB-month figure, so delete old codespaces and keep big videos out of the repository. For large files see [Git LFS, DVC and Object Storage](post:large-files-git-lfs-dvc-object-storage).

## Keep your hours

- Stop a codespace when you finish. An idle one still uses time until it times out, and 30 minutes is the default.
- Delete old ones.
- Store sample clips small.
- Check your usage on the billing page once a week.

## A simple routine

Keep your project in a repository, use Codespaces for coding and Copilot for help, and publish the result with GitHub Pages. For the Copilot side, see the [student Copilot setup](post:github-copilot-student-free-setup-and-tips). That whole path is free for a student, within the limits above, and it is close to how a team works.

*Last checked: 23 December 2026.*

Primary references: [Codespaces billing](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces) and [Student Developer Pack offers](https://education.github.com/pack/offers).
