---
title: "Why the First YOLO Inference Takes Seconds"
description: "In a fresh Python process the first YOLO11 predict call took 2.5 to 3 seconds, on GPU and CPU alike. Warm up before you accept real frames."
category: "Edge Hardware and Deployment"
date: 2027-01-05
tags: [latency, warmup, cold-start, yolo11]
---

A health check times out, or the first camera frame after a restart is missed. Both can come from the same thing: the first call is nothing like the later ones.

## How I measured it

Each run started a new Python process, imported the libraries, loaded the weights and called `predict()` six times on a blank 720p frame. The table shows the median of five processes.

| Model and device | Imports (s) | Weights load (s) | First call (ms) | Second (ms) | Sixth (ms) |
|---|---|---|---|---|---|
| n gpu | 3.3 | 0.049 | 2945 | 67 | 16.0 |
| n cpu | 3.31 | 0.049 | 2505 | 103 | 42.9 |
| s gpu | 3.28 | 0.062 | 3000 | 69 | 18.2 |
| s cpu | 3.26 | 0.06 | 2552 | 137 | 77.4 |
| m gpu | 3.31 | 0.089 | 2988 | 70 | 19.0 |
| m cpu | 3.28 | 0.09 | 2705 | 257 | 192.1 |

![Bar chart of first call times between 2.5 and 3 seconds for every model and device](img:yolo-first-inference-is-slow-warmup.png "Median of five fresh processes.")

The weights load in under a tenth of a second. Importing the libraries takes about 3.3 seconds, and the first call another 2.5 to 3. The model size barely matters, so this is setup work, not arithmetic.

## What I would do

Run a dummy frame at the real input size when the service starts, and only then report ready. Allow for six seconds or more after a restart in watchdog settings. See [watchdogs for unattended boxes](post:watchdogs-for-unattended-edge-boxes), [updating models on edge devices](post:updating-models-on-edge-devices) and [profiling a Python vision pipeline](post:profiling-a-python-vision-pipeline).

## Limits

One laptop with an SSD. A small board with an SD card will be slower to import. I did not measure which part of the first call costs most.

## Raw numbers

The script is [month_gpu.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_gpu.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month), so you can check every figure here.

## Related reading

- [On a GPU, Smaller Input Did Not Make YOLO Faster](post:yolo-input-size-gpu-latency-rtx-3050)
