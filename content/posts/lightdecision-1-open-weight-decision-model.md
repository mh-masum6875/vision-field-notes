---
title: "LightDecision-1: Open Model That Picks an Option From Images"
description: "LightDecision-1 is a new open-weight model that scores written options against an image or video frame. What it does and where it could fit."
category: "Tools and Workflow"
date: 2026-11-30
updated: 2026-12-08
tags: [news, multimodal, decision-model, open-weights, edge-ai]
retired: true
---

A new paper and open model, LightDecision-1, was published on 30 November 2026. It is not a detector, and it does not draw boxes. It takes a visual state, a question and a list of options written in plain language, and returns a probability for each option in one forward pass. This article covers what the authors report and what that could mean for a camera-based project. I have not run the model myself, so everything below comes from the paper, the model card and the repository.

## What it does

You give it three things: a state (the paper says text, images or video frames), a query, and a set of candidate answers or actions. The number of options and their wording can change from one request to the next. The output is a probability for every option, produced in a single forward pass rather than by generating text one token at a time.

A typical request might look like this: a frame from a camera, the question "what should the robot do next?", and the options "wait", "move left", "pick up the box". The model scores all three at once.

![A diagram. An image, a question and a list of written options go into the model. A single forward pass produces one probability per option, shown as four bars that add up to one.](img:lightdecision-1-open-weight-decision-model-one-pass.png "The model scores every written option at once instead of generating an answer token by token.")

## How it is built

According to the paper:

- **Separate branches for options.** Each option is encoded in its own branch that shares the same state and query. A permutation-equivariant attention head then compares the options with each other. The point is that reordering the options does not change the probability each one gets. The paper reports no selection flips and a very small probability drift when options are shuffled.
- **Two training stages.** Supervised fine-tuning on hard and soft labels sets up the decision format. Reinforcement learning then trains for calibrated probabilities.
- **Sizes and base.** There are 4B and 27B versions. The model cards list Qwen3.5-4B and Qwen3.5-27B as their parent models.

## What the authors report

- On two embodied-agent benchmarks, the 27B model reaches 41.33% progress on GameWorld and 48.67% success on EmbodiedBench-Habitat. The paper says that is 5.3 and 1.3 points above the strongest baselines it tested.
- One detail worth knowing: in the paper's main table, the GameWorld baseline that is 5.3 points behind is a proprietary model, not an open-weight one.
- On speed, the paper claims sub-second latency, with a P95 of 0.31 s for the 4B model and 0.76 s for the 27B model. These were measured on a text and image benchmark, at batch size 1, on a single data-centre-class GPU.

None of these numbers say anything about detection, tracking or counting. They are about choosing actions in games and simulated environments.

## Where it might fit, and where it will not

It could suit work where the real question is a choice rather than a location: picking the next action for a robot, picking which of several labels or descriptions fits a scene, or ranking candidate answers. If your project is a detector with a threshold, this is not a replacement. A detector tells you where things are. This model tells you which written option best fits the state you gave it. For a hosted model that reads video, see [GPT-6.3 Astra video understanding](post:gpt-6-3-astra-video-understanding-cost-and-access).

Things to weigh before trying it:

- **Hardware.** The weight files are about 9.2 GB for the 4B model and 52.3 GB for the 27B, and GPU memory has to cover image processing and caches on top. The repository asks for Python 3.11 or later and CUDA-enabled PyTorch with BF16. That is a GPU machine, not a small edge board.
- **Latency.** Sub-second at batch size 1 on a strong GPU is not the same as real-time on your device. Measure it yourself. See [Measuring FPS and Latency Correctly](post:measuring-fps-and-latency-correctly).
- **Option count.** The paper notes practical limits from the attention matrix as the number of options grows.
- **Harder settings.** The authors say the model still struggles in longer-horizon and visually complex environments. The 4B model card also shows other 4B models doing better on some of its text metrics, so check the table for the one that matches your task.
- **Calibration is a claim to test.** The model is trained for calibrated probabilities, but on your data it still needs checking. The same caution applies as for detectors: [a confidence score is not a probability](post:detector-confidence-is-not-a-probability) until you have measured it.
- **Licence.** The repository code is MIT, and both model cards also list MIT. The repository says the model weights and runtime dependencies keep their own licences, so check them before building anything commercial on it.

## How to try the 4B model

The repository's instructions, as of this writing:

1. Clone the repository and install it with `python -m pip install -e ".[cuda,serve]"`.
2. Run `lightdecision doctor` to check the environment.
3. Run inference with `lightdecision infer --model shenjunhao/lightdecision-1-4b --request examples/decision.json`.

There is also a Python interface that returns the probabilities per option. If you try it on your own frames, keep a small set of fixed frames with known right answers and re-run it after every change. [Building a replay set](post:building-a-replay-set) describes the habit.

## Sources

- [Paper page (arXiv 2611.37375)](https://huggingface.co/papers/2611.37375)
- [Model collection on Hugging Face](https://huggingface.co/collections/shenjunhao/lightdecision-1)
- [4B model card](https://huggingface.co/shenjunhao/lightdecision-1-4b)
- [Repository on GitHub](https://github.com/LightDecision/lightdecision-1)
