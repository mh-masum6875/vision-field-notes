---
title: "FP16, ONNX and INT8: What Happens to YOLO Accuracy"
description: "YOLO11s on 1,000 COCO images: FP16 matched FP32, ONNX matched PyTorch at the same input shape, and dynamic INT8 lost 0.009 AP."
category: "Edge Hardware and Deployment"
date: 2027-01-19
tags: [fp16, int8, onnx, quantization]
---

Speed posts often skip the other half: did the answers change? Here is the accuracy of the same small model in several formats.

## How I measured it

COCO val2017 is 5,000 everyday photographs with 80 labelled classes. For this test I used every fifth image, 1,000 in all, the standard YOLO11 weights, a 640 input and pycocotools for scoring. AP is the usual COCO average over IoU 0.5 to 0.95. AP50 only asks for 50% overlap. The ONNX runs used a square 640 input on the CPU, so they are compared with a PyTorch run using the same shape.

| Format | AP | AP50 | Small AP |
|---|---|---|---|
| PyTorch FP32 | 0.458 | 0.626 | 0.303 |
| PyTorch FP16 | 0.458 | 0.627 | 0.303 |
| PyTorch FP32, square input | 0.463 | 0.631 | 0.304 |
| ONNX FP32 | 0.463 | 0.631 | 0.303 |
| ONNX INT8 dynamic | 0.454 | 0.627 | 0.283 |

![Bar chart of nearly equal AP for all formats](img:fp16-onnx-int8-accuracy-yolo11.png "1,000 COCO images.")

The INT8 file here is the dynamic quantization from my [earlier INT8 speed test](post:yolo-int8-dynamic-quantization-slower-on-cpu), which made it much slower on this CPU. So it loses a little accuracy and a lot of time. Static quantization with calibration data is a different method and I have not measured it.

Comparing shapes matters too: the square input scored a little higher than the default rectangular one, a difference that could easily be blamed on an export.

## What I would do

Use FP16 on the GPU without worry. After any export, score both versions with the same input shape. See [INT8 quantization explained](post:int8-quantization-explained), [exporting to ONNX](post:export-yolo-to-onnx) and [ONNX vs OpenVINO](post:onnx-vs-openvino).

## Limits

COCO photos are not camera footage, and 1,000 of them is a sample. I would not read anything into a gap of a few thousandths. The numbers are for these weights and Ultralytics 8.4.214.

## Raw numbers

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc), so you can check every figure here.
