---
title: "Blur and Motion Blur: How Fast YOLO Accuracy Falls"
description: "A 9 pixel motion blur takes YOLO11s from 0.46 to 0.31 AP on COCO, and 25 pixels to 0.09. Gaussian blur table too."
category: "Video Analytics"
date: 2027-01-15
tags: [motion-blur, focus, shutter, yolo11]
---

A moving person under a slow shutter smears across the frame. An out of focus lens softens everything. I simulated both.

## How I measured it

COCO val2017 is 5,000 everyday photographs with 80 labelled classes. For this test I used every fifth image, 1,000 in all, the standard YOLO11 weights, a 640 input and pycocotools for scoring. AP is the usual COCO average over IoU 0.5 to 0.95. AP50 only asks for 50% overlap. Motion blur is a horizontal line filter of the given length in the original image pixels. Gaussian blur stands in for bad focus.

## Motion blur

| Images | YOLO11s AP | YOLO11s AP50 | YOLO11s small AP | YOLO11n AP |
|---|---|---|---|---|
| sharp | 0.458 | 0.626 | 0.303 | 0.390 |
| motion 5 px | 0.408 | 0.571 | 0.211 | 0.335 |
| motion 9 px | 0.311 | 0.449 | 0.110 | 0.240 |
| motion 15 px | 0.191 | 0.289 | 0.052 | 0.123 |
| motion 25 px | 0.090 | 0.141 | 0.011 | 0.053 |

![Bar chart of AP falling steeply as motion blur length grows](img:blur-and-motion-blur-yolo-accuracy.png "1,000 COCO images.")

## Out of focus

| Images | YOLO11s AP | YOLO11s AP50 | YOLO11s small AP | YOLO11n AP |
|---|---|---|---|---|
| sharp | 0.458 | 0.626 | 0.303 | 0.390 |
| Gaussian sigma 1 | 0.443 | 0.608 | 0.257 | 0.377 |
| Gaussian sigma 2 | 0.385 | 0.534 | 0.181 | 0.323 |
| Gaussian sigma 3 | 0.317 | 0.449 | 0.125 | 0.246 |
| Gaussian sigma 5 | 0.171 | 0.251 | 0.032 | 0.111 |

Motion blur does damage early: nine pixels already costs 0.147 AP. Small objects go first, from 0.303 to 0.110.

## What I would do

Set a shutter speed that keeps movement to a few pixels, and add light if the image gets too dark. Check for soft focus with a sharpness alarm. See [exposure, shutter and gain](post:exposure-shutter-speed-and-gain-for-detection), [detecting a dirty or blurred camera](post:detect-dirty-blocked-moved-camera) and [site surveys](post:site-surveys-before-promising-results).

## Limits

COCO photos are not camera footage, and 1,000 of them is a sample. I would not read anything into a gap of a few thousandths. The numbers are for these weights and Ultralytics 8.4.214. Real motion blur affects only the moving object and follows its direction.

## Raw numbers

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc), so you can check every figure here.
