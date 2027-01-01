---
title: "Qwen4-35B-A3B: Can You Run It on Your Own Machine?"
description: "Qwen4-35B-A3B is Apache 2.0 and reads images and video, but common local downloads are about 36 GB. What to check before you try it."
category: "AI Tools"
date: 2026-12-08
tags: [news, qwen, vlm, local-llm, video]
retired: true
---

Qwen4-35B-A3B is an open-weight model from Alibaba's Qwen team that takes text, images and video, released under Apache 2.0. You can run it yourself, but not on a small machine. The default download in [Ollama's library](https://ollama.com/library/qwen4/tags) is listed at about 36 GB. The "3B" in the name does not mean it fits where a 3B model fits.

*Last checked 8 December 2026.*

The weights appeared on Hugging Face on 3 December 2026. The facts here come from the [official model card](https://huggingface.co/Qwen/Qwen4-35B-A3B), the file listings, and [TechNode's report of 4 December](https://technode.com/2026/12/04/alibaba-opens-qwen4-35b-a3b-with-multimodal-input-and-million-token-context/). I have not run the model, so nothing below is a measurement of mine.

## What was released

According to the model card:

- A mixture-of-experts language model with 35B parameters, of which about 3B are active for each token.
- On top of that, 20B of "n-gram embedding" parameters and a 2B module for multi-token prediction.
- A vision encoder, so images and video can go in with the text.
- A native context length of 1,048,576 tokens.
- Four reasoning levels: `xhigh`, `high` (the default), `low` and `off`.
- Apache 2.0 license.

There is also an FP8 version, and the same model is offered as a hosted API on Qwen Cloud. I did not check the API price.

## Why "35B-A3B" misleads

"A3B" describes how much of the model does the work for each token. It affects speed more than size. The rest of the weights still have to live somewhere, because the next token may be routed to different experts.

The 20B of n-gram embeddings adds to the total as well. The card says they improve quality without extra compute or accelerator memory overhead. How much that helps on your machine depends on whether your inference engine keeps them off the GPU. Check this before you assume it.

These are the download sizes at the time of checking:

| Version | Where | Listed size |
| --- | --- | --- |
| Full BF16 weights | Hugging Face repository | about 114 GB |
| FP8 weights | Hugging Face repository | about 60 GB |
| Default tag (`qwen4:35b-a3b`) | Ollama | about 36 GB |
| Q4 tag | Ollama | about 37 GB |

A download size is not a memory requirement. Running a model also needs room for the context cache and, for pictures and video, the vision encoder. Treat the file size as the lower end of what you should plan for.

## What this means for common hardware

My reading of those sizes, not a test:

- **A laptop GPU with 8 GB of video memory** will not hold the model. Some engines can split it between GPU and system memory, which is usually much slower.
- **A single 24 GB card** is still smaller than the 36 GB download, so expect offloading.
- **A machine with large unified or system memory** may load a quantised version. Speed is the open question.
- **A Raspberry Pi or an 8 GB Jetson** is out. See [memory budgets on small boards](post:memory-budgets-on-small-boards).

If you only want to try the model, a hosted API is the cheaper first step. My list of [free LLM APIs and their limits](post:free-llm-apis-for-developers-and-their-limits) covers other options, though I have not checked whether any of them serves this model.

## Notes for video work

A model that accepts video is interesting if you build camera analytics. A few details in the card matter:

- With vLLM, the card says video is sampled at 2 frames per second by default. Anything that happens between samples may be missed.
- You can change the sampling rate per request in vLLM if the server is started with `--media-io-kwargs '{"video": {"num_frames": -1}}'`. The card says this is currently supported only in vLLM.
- The shipped video size setting is deliberately conservative. For hour-long videos the card suggests raising `longest_edge`, which costs many more tokens.

It is not a replacement for a detector that has to answer on every frame. A sensible use to test is a second look: your detector raises an event, and the model describes or checks that short clip. The same goes for reading text in a frame: compare it with a dedicated OCR step on your own footage before you rely on it.

For labelling or zero-shot detection, see what I wrote about [Ultralytics VLM](post:ultralytics-vlm-zero-shot-detection-what-you-get). It is a different product with a different aim.

## How to try it

The card lists vLLM, SGLang and TokenSpeed for serving, and llama.cpp, Ollama, Unsloth, MLX and LiteRT-LM for local use.

1. Update your engine first. This is a new architecture, and the card recommends the latest framework versions.
2. Check the free disk space before pulling tens of gigabytes.
3. Start with a short context. Asking for the full million tokens is the quickest way to run out of memory.
4. If speed matters, note that the card reports an update on 7 December to the multi-token prediction module. If you downloaded before that, pull again. The card says the main weights did not change.
5. Qwen's reference tokenizer needs `trust_remote_code=True`. That runs code from the repository, so read it or pin a revision first.

## What is still unclear

- How fast it is on consumer hardware. I found no independent measurements that I would rely on.
- How accurate it is on your images. The card publishes benchmark scores, some from third parties and some from Qwen's own tests, but none of them is your camera.
- How much memory each engine needs with vision input and a long context.

If you plan to build on it, make a small [replay set from your own footage](post:building-a-replay-set) and compare it with whatever you use now. That answers more than any leaderboard.
