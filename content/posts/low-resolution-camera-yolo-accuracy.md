---
title: "How Low Can Camera Resolution Go Before YOLO Suffers?"
description: "Shrinking COCO images and scaling them back: half size costs YOLO11s little, a quarter drops it to 0.35 AP, with small objects hit hardest."
category: "Video Analytics"
date: 2027-01-23
tags: [resolution, substream, yolo11, cameras]
---

A substream or a far away zoom gives you fewer real pixels, even if the frame is later scaled up. I measured what that loses.

## How I measured it

COCO val2017 is 5,000 everyday photographs with 80 labelled classes. For this test I used every fifth image, 1,000 in all, the standard YOLO11 weights, a 640 input and pycocotools for scoring. AP is the usual COCO average over IoU 0.5 to 0.95. AP50 only asks for 50% overlap. Each image was shrunk by the factor and enlarged back to its original size, so only the detail changed.

| Images | YOLO11s AP | YOLO11s AP50 | YOLO11s small AP | YOLO11n AP |
|---|---|---|---|---|
| original | 0.458 | 0.626 | 0.303 | 0.390 |
| 75% scale | 0.454 | 0.619 | 0.285 | 0.387 |
| 50% scale | 0.435 | 0.598 | 0.251 | 0.372 |
| 35% scale | 0.398 | 0.557 | 0.192 | 0.340 |
| 25% scale | 0.351 | 0.501 | 0.138 | 0.291 |

![Bar chart of AP falling slowly to half scale and faster below](img:low-resolution-camera-yolo-accuracy.png "1,000 COCO images.")

The overall score holds well to half scale. Small object AP tells a harsher story: 0.303 originally, 0.251 at half and 0.138 at a quarter.

## What I would do

A substream is fine when your objects are large in the view. Check the smallest object you must find before choosing it. See [main stream or substream](post:main-stream-or-substream-for-analytics), [pixels on target](post:how-many-pixels-on-target-camera-distance-and-lens) and [best cameras for computer vision](post:best-cameras-for-computer-vision).

## Limits

COCO photos are not camera footage, and 1,000 of them is a sample. I would not read anything into a gap of a few thousandths. The numbers are for these weights and Ultralytics 8.4.214. COCO images are already modest in size, usually around 640 pixels wide.

## Raw numbers

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc), so you can check every figure here.
