---
title: "Importing torch Costs More Memory Than the Model"
description: "In one Python process, importing torch added 461 MB of memory. A YOLO11s ONNX session added 50 MB. Drop torch on small devices."
category: "Edge Hardware and Deployment"
date: 2027-01-29
tags: [memory, onnx-runtime, torch, edge]
---

On a board with little RAM, the libraries can take more than the model. I printed memory use after each import.

## How I measured it

One fresh process on Windows, importing in the order shown, then loading a YOLO11s ONNX file and running it once. Each figure is resident memory at that point.

| After | Resident memory (MB) |
|---|---|
| Python | 18 |
| numpy | 30 |
| OpenCV | 37 |
| ONNX Runtime | 59 |
| torch | 520 |
| Ultralytics | 529 |
| model session | 579 |
| first run | 663 |

![Bar chart with a large jump in memory at the torch import](img:python-import-memory-torch-opencv-onnxruntime.png "Cumulative.")

Everything up to ONNX Runtime fits in under 100 MB. Torch is the big step. If inference runs through ONNX Runtime, you do not need torch or Ultralytics in the deployed service at all, as long as you write the pre and post processing yourself.

## What I would do

For a tight memory budget, export to ONNX and leave training libraries out of the runtime image. Test that your own preprocessing matches. See [memory budgets on small boards](post:memory-budgets-on-small-boards), [dockerizing a vision app](post:dockerize-a-computer-vision-app) and [preprocessing mismatches](post:preprocessing-mismatches-that-cost-accuracy).

## Limits

A single run on Windows. Linux and ARM builds have different sizes, and import order changes what each step is charged with.

## Raw numbers

The script is [month_cpu.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_cpu.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month), so you can check every figure here.
