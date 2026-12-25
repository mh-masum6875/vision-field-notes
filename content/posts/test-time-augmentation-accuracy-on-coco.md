---
title: "Is augment=True Worth It? TTA Accuracy on COCO"
description: "Ultralytics test-time augmentation moved YOLO11s AP from 0.458 to 0.464 on 1,000 COCO images, helping large objects and not small ones."
category: "YOLO and Detection Basics"
date: 2027-01-11
tags: [tta, augmentation, yolo11, accuracy]
---

Test-time augmentation runs the model on scaled and flipped copies of an image and merges the results. It costs time. Here is what it bought.

## How I measured it

COCO val2017 is 5,000 everyday photographs with 80 labelled classes. For this test I used every fifth image, 1,000 in all, the standard YOLO11 weights, a 640 input and pycocotools for scoring. AP is the usual COCO average over IoU 0.5 to 0.95. AP50 only asks for 50% overlap. The only change was `augment=True`.

| Run | AP | AP50 | AP75 | Small | Large |
|---|---|---|---|---|---|
| YOLO11n | 0.390 | 0.545 | 0.425 | 0.215 | 0.612 |
| YOLO11n TTA | 0.388 | 0.543 | 0.427 | 0.209 | 0.624 |
| YOLO11s | 0.458 | 0.626 | 0.497 | 0.303 | 0.669 |
| YOLO11s TTA | 0.464 | 0.627 | 0.503 | 0.301 | 0.702 |

![Grouped bar chart of small gains from TTA, mostly on large objects](img:test-time-augmentation-accuracy-on-coco.png "1,000 COCO images.")

For the nano model the AP change is -0.002, which I would call nothing. For the small model it is +0.006, with large objects up +0.033.

## What I would do

I would not use it for live video. A step up in model size gives far more accuracy. It can make sense for offline labelling help. See [what TTA does and costs](post:test-time-augmentation-for-detection), [RF-DETR 1.13 and TTA](post:rf-detr-1-13-release-test-time-augmentation) and [pseudo labelling with a larger model](post:pseudo-labelling-with-a-larger-model).

## Limits

COCO photos are not camera footage, and 1,000 of them is a sample. I would not read anything into a gap of a few thousandths. The numbers are for these weights and Ultralytics 8.4.214. Other augmentation recipes than the Ultralytics one may do better.

## Raw numbers

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc), so you can check every figure here.

## Related reading

- [A Sideways Camera Cuts YOLO Accuracy by More Than Half](post:rotated-camera-yolo-accuracy)
