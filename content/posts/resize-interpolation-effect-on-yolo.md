---
title: "Which OpenCV Resize Interpolation Should Feed YOLO?"
description: "Nearest, linear, area, cubic and Lanczos resizing before YOLO11s on 1,000 COCO images. Only nearest was measurably worse. Use linear and move on."
category: "YOLO and Detection Basics"
date: 2027-01-25
tags: [opencv, interpolation, resize, preprocessing]
---

Resize method arguments come up whenever a pipeline is tuned. The accuracy difference is small enough to settle quickly.

## How I measured it

COCO val2017 is 5,000 everyday photographs with 80 labelled classes. For this test I used every fifth image, 1,000 in all, the standard YOLO11 weights, a 640 input and pycocotools for scoring. AP is the usual COCO average over IoU 0.5 to 0.95. AP50 only asks for 50% overlap. I resized the long side to 640 with each method before passing the image in.

| Method | AP | AP50 | Small AP |
|---|---|---|---|
| nearest | 0.452 | 0.620 | 0.286 |
| linear | 0.458 | 0.626 | 0.303 |
| area | 0.457 | 0.625 | 0.295 |
| cubic | 0.459 | 0.626 | 0.303 |
| lanczos | 0.459 | 0.626 | 0.303 |

![Bar chart of five nearly equal results with nearest slightly lower](img:resize-interpolation-effect-on-yolo.png "1,000 COCO images.")

Nearest loses about 0.007 AP, more on small objects. The other four are within 0.001 of each other.

## What I would do

Use linear. It matches what most training pipelines do. Spend the effort on lighting, camera placement and labels. See [preprocessing cost](post:yolo-preprocessing-cost-resize-and-decode), [OpenCV essentials](post:opencv-essentials-for-cv-engineers) and [preprocessing mismatches](post:preprocessing-mismatches-that-cost-accuracy).

## Limits

COCO photos are not camera footage, and 1,000 of them is a sample. I would not read anything into a gap of a few thousandths. The numbers are for these weights and Ultralytics 8.4.214. With much larger source frames the shrink factor is bigger, and area averaging may matter more.

## Raw numbers

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc), so you can check every figure here.
