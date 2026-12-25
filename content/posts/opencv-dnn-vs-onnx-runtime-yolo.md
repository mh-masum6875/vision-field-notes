---
title: "OpenCV dnn vs ONNX Runtime for YOLO11"
description: "The same YOLO11s ONNX file took 94 ms in ONNX Runtime and 138 ms in OpenCV dnn on a Ryzen 5 CPU, with near identical outputs."
category: "Tools and Workflow"
date: 2027-01-27
tags: [opencv, onnx-runtime, yolo11, deployment]
---

OpenCV can run ONNX models itself, which removes a dependency. The question is what you pay in speed, and whether the answers match.

## How I measured it

One YOLO11s export, a random 640 input, six threads for both, median of 20 calls, three repeats.

| Runtime | Best median (ms) | Worst median (ms) |
|---|---|---|
| ONNX Runtime | 94.171 | 109.591 |
| OpenCV dnn | 138.011 | 139.763 |

![Bar chart with ONNX Runtime faster than OpenCV dnn](img:opencv-dnn-vs-onnx-runtime-yolo.png "CPU, six threads.")

The largest difference between the two output arrays was 0.00089, which is rounding noise. So this is a speed choice only: OpenCV took about 1.5 times as long.

## What I would do

Use ONNX Runtime if speed matters. OpenCV dnn is reasonable for a small tool where one less package is worth a slower model. See [exporting to ONNX](post:export-yolo-to-onnx), [PyTorch against ONNX Runtime](post:pytorch-vs-onnx-runtime-yolo11-n-s-m) and [CPU inference options](post:cpu-only-inference-openvino-onnx-runtime).

## Limits

One model, one CPU, OpenCV 5.0 from pip. Other builds of OpenCV can use other backends.

## Raw numbers

The script is [month_cpu.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_cpu.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month), so you can check every figure here.
