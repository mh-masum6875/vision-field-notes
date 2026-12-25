---
title: "RTX 3050 Laptop vs CPU for YOLO11: How Much Faster?"
description: "Four YOLO11 sizes timed end to end on a laptop RTX 3050 and on its Ryzen 5 CPU. The gap grows from about 3 times to about 10 times with model size."
category: "Edge Hardware and Deployment"
date: 2026-12-26
tags: [gpu, rtx-3050, yolo11, latency]
---

My earlier timing posts used only the CPU of this laptop. It also has a small NVIDIA card, an RTX 3050 with 4 GB, so here is the same job on both.

## How I measured it

One photograph, `predict()` at 640 in PyTorch, after ten warm-up calls. The total covers preprocessing, the forward pass and NMS. It does not include decoding a video.

| Model | GPU total (ms) | CPU total (ms) | Times faster | GPU forward (ms) | CPU forward (ms) |
|---|---|---|---|---|---|
| YOLO11n | 16.64 | 52.14 | 3.1 | 12.72 | 48.47 |
| YOLO11s | 16.92 | 107.43 | 6.3 | 13.06 | 100.73 |
| YOLO11m | 26.58 | 260.45 | 9.8 | 22.12 | 254.67 |
| YOLO11l | 33.61 | 337.87 | 10.1 | 29.51 | 332.51 |

![Bar chart comparing GPU and CPU time per image; the CPU bars grow steeply with model size](img:laptop-rtx-3050-vs-cpu-yolo11-speed.png "Medians, RTX 3050 laptop GPU and Ryzen 5 4600H.")

On the GPU the nano and small models take almost the same time. At one image at a time they are not using the card fully, and preprocessing plus NMS (about 3.4 ms) is a visible share of the total.

## What I would do

On a GPU like this there is little reason to pick nano over small for a single stream, since small is more accurate. On CPU only, size matters a lot. Before buying hardware, [measure FPS and latency correctly](post:measuring-fps-and-latency-correctly), check [how many frames per second the job needs](post:how-many-fps-does-analytics-need) and read [CPU inference with OpenVINO and ONNX Runtime](post:cpu-only-inference-openvino-onnx-runtime).

## Limits

One laptop, plugged in, single image. Exported formats such as TensorRT or ONNX would change both columns.

## Raw numbers

The script is [month_gpu.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_gpu.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month), so you can check every figure here.

## Related reading

- [On a GPU, Smaller Input Did Not Make YOLO Faster](post:yolo-input-size-gpu-latency-rtx-3050)
- [Is FP16 Faster Than FP32? Only for Bigger YOLO Models](post:fp16-vs-fp32-laptop-gpu-yolo)
