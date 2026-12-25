---
title: "Is FP16 Faster Than FP32? Only for Bigger YOLO Models"
description: "On a laptop RTX 3050, FP16 cut YOLO11m and l forward time by 30 to 35%, while n and s ran slightly slower than in FP32. Figures for all four sizes."
category: "Edge Hardware and Deployment"
date: 2027-01-26
tags: [fp16, half-precision, gpu, yolo11]
---

`half=True` is often suggested as free speed. Whether it is depends on how much work the model gives the card.

## How I measured it

Forward pass at 640, batch 1, median of 100 calls after warm-up, repeated three times. Memory is peak tensor memory reported by PyTorch.

| Model | FP32 (ms) | FP16 (ms) | FP32 memory (MB) | FP16 memory (MB) |
|---|---|---|---|---|
| yolo11n | 12.34 | 13.2 | 66 | 49 |
| yolo11s | 12.61 | 13.38 | 115 | 113 |
| yolo11m | 25.45 | 16.47 | 250 | 249 |
| yolo11l | 35.64 | 24.72 | 402 | 127 |

![Bar chart: FP16 much faster for m and l, not for n and s](img:fp16-vs-fp32-laptop-gpu-yolo.png "Batch of one.")

For the two small models the time is set by per call overhead, so halving the arithmetic does not show. For the larger two it does. Accuracy did not change in my [format comparison](post:fp16-onnx-int8-accuracy-yolo11).

## What I would do

Turn FP16 on for medium and large models. For small ones it saves little time at batch one, though it can help once you batch. See [TensorRT speed-up](post:tensorrt-speedup-guide), [choosing a model size](post:choosing-yolo-model-size) and [measuring latency](post:measuring-fps-and-latency-correctly).

## Limits

One card and one PyTorch build. The memory figures for some runs include cache effects and are not all comparable.

## Raw numbers

The script is [month_gpu.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_gpu.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month), so you can check every figure here.

## Related reading

- [GPU Video Pipeline: Where the FPS Actually Goes](post:gpu-video-pipeline-fps-reader-thread)
