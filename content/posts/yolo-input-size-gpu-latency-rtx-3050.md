---
title: "On a GPU, Smaller Input Did Not Make YOLO Faster"
description: "YOLO11 n and s on an RTX 3050 took about 13 ms at every input size from 320 to 640. Time only climbs above that, so shrinking the input bought nothing."
category: "Edge Hardware and Deployment"
date: 2027-01-24
tags: [gpu, input-size, latency, yolo11]
---

On a CPU, a smaller input is an easy speed gain. I expected the same on the GPU and did not get it.

## How I measured it

Forward pass only, batch of one, random input, median of 100 calls after warm-up, FP32 and FP16.

| Input | n FP32 | n FP16 | s FP32 | s FP16 |
|---|---|---|---|---|
| 320 | 13.63 | 13.55 | 13.26 | 13.54 |
| 480 | 12.55 | 13.69 | 12.73 | 14.09 |
| 640 | 12.5 | 13.19 | 13.19 | 13.03 |
| 800 | 12.04 | 13.38 | 19.77 | 12.66 |
| 960 | 12.55 | 13.3 | 26.32 | 16.24 |
| 1280 | 21.79 | 13.75 | 46.31 | 26.77 |

Milliseconds per call.

![Line chart flat near 13 ms up to 640, rising only for the small model and larger sizes](img:yolo-input-size-gpu-latency-rtx-3050.png "Forward pass only.")

Up to 640 the time does not move. A single small image does not give the card enough work, so fixed overhead per call dominates. That is my explanation and I have not profiled it. Above 640 the small model in FP32 starts to climb.

## What I would do

For one stream on a GPU, do not shrink the input to save time; you would lose accuracy for nothing. To use the spare capacity, batch several cameras together. See [latency by input size on CPU](post:yolo-input-size-cpu-latency-measured), [TensorRT speed-up](post:tensorrt-speedup-guide) and [sharing an accelerator](post:sharing-one-accelerator-across-streams).

## Limits

PyTorch on Windows. TensorRT would likely change the floor. No preprocessing or NMS included.

## Raw numbers

The script is [month_gpu.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_gpu.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month), so you can check every figure here.

## Related reading

- [Is FP16 Faster Than FP32? Only for Bigger YOLO Models](post:fp16-vs-fp32-laptop-gpu-yolo)
