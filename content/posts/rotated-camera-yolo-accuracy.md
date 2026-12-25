---
title: "A Sideways Camera Cuts YOLO Accuracy by More Than Half"
description: "Rotating COCO images 90 degrees took YOLO11s from 0.46 to 0.18 AP. Mirroring changed almost nothing. Rotate frames upright before detection."
category: "YOLO and Detection Basics"
date: 2027-01-18
tags: [rotation, camera-mounting, yolo11, augmentation]
---

Cameras get mounted sideways in narrow corridors, or upside down under a shelf. A detector trained on upright photos does not like it.

## How I measured it

COCO val2017 is 5,000 everyday photographs with 80 labelled classes. For this test I used every fifth image, 1,000 in all, the standard YOLO11 weights, a 640 input and pycocotools for scoring. AP is the usual COCO average over IoU 0.5 to 0.95. AP50 only asks for 50% overlap. Images were rotated or mirrored, then the predicted boxes were mapped back before scoring.

| Image | AP | AP50 |
|---|---|---|
| upright | 0.458 | 0.626 |
| mirrored | 0.454 | 0.623 |
| rotated 90 degrees | 0.179 | 0.248 |
| rotated 180 degrees | 0.222 | 0.313 |

![Bar chart: mirrored equals upright, rotated images score under half](img:rotated-camera-yolo-accuracy.png "1,000 COCO images.")

## Classes hit hardest at 90 degrees

| Class | Upright AP | Rotated AP |
|---|---|---|
| bus | 0.746 | 0.088 |
| toaster | 0.650 | 0.000 |
| microwave | 0.644 | 0.013 |
| laptop | 0.735 | 0.138 |
| sheep | 0.600 | 0.011 |
| train | 0.786 | 0.220 |

Things that only appear one way up in life, such as a bus or a laptop, lose nearly everything.

## What I would do

Rotate the frame upright in your pipeline, which is one OpenCV call, and rotate zone coordinates to match. If the view is top down, train with rotation augmentation. See [data augmentation](post:data-augmentation-for-detection), [fisheye and 360 cameras](post:fisheye-and-360-camera-analytics) and [per camera configuration](post:per-camera-configuration-at-scale).

## Limits

COCO photos are not camera footage, and 1,000 of them is a sample. I would not read anything into a gap of a few thousandths. The numbers are for these weights and Ultralytics 8.4.214. Only right angles were tested, not a small tilt.

## Raw numbers

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc), so you can check every figure here.

## Related reading

- [What max_det Does to YOLO Accuracy](post:max-det-effect-on-yolo-accuracy)
