---
title: "YOLO11 n vs s vs m vs l: Accuracy Measured on All of COCO val"
description: "I scored four YOLO11 sizes on all 5,000 COCO val images. AP goes 0.387, 0.457, 0.506, 0.523. The last step buys very little."
category: "YOLO and Detection Basics"
date: 2026-12-26
tags: [yolo11, accuracy, coco, model-size]
---

Choosing a model size is a trade of accuracy against time. Time is the easy half to find. This is the accuracy side, measured instead of copied from a table.

## How I measured it

COCO val2017 is 5,000 everyday photographs with 80 labelled classes. I ran all of them with the standard Ultralytics weights and scored with pycocotools. AP is the usual COCO average over IoU 0.5 to 0.95. AP50 only asks for 50% overlap.

| Model | AP | AP50 | AP small | AP medium | AP large |
|---|---|---|---|---|---|
| YOLO11n | 0.387 | 0.541 | 0.195 | 0.424 | 0.561 |
| YOLO11s | 0.457 | 0.623 | 0.278 | 0.502 | 0.625 |
| YOLO11m | 0.506 | 0.673 | 0.335 | 0.560 | 0.664 |
| YOLO11l | 0.523 | 0.687 | 0.354 | 0.580 | 0.684 |

![Bar chart of AP and small object AP rising from YOLO11n to YOLO11l, with a small gain from m to l](img:yolo11-n-s-m-l-coco-accuracy-compared.png "All 5,000 images, input 640.")

Going from n to s adds 0.070 AP. From s to m adds 0.049. From m to l adds only 0.016. Small objects are the weak point at every size: even the large model scores 0.354 on them against 0.684 on large ones.

My figures land close to the ones Ultralytics publishes, which is a useful check that the scoring is set up correctly.

## What I would do

Start with s. Move to m if the errors you see on your own footage justify the extra time, and test l only if m is close but not enough. For the wider trade-off see [choosing a YOLO model size](post:choosing-yolo-model-size). If small objects are the problem, a larger model helps less than you might hope; look at [how many pixels are on the target](post:how-many-pixels-on-target-camera-distance-and-lens) and [what mAP hides](post:what-map-hides).

## Limits

COCO photos are not camera footage. A model fine-tuned on your own classes can rank differently.

## Raw numbers

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc), so you can check every figure here.

## Related reading

- [How Far Can You Compress JPEG Before YOLO Gets Worse?](post:jpeg-quality-effect-on-yolo-accuracy)
- [Does the NMS IoU Threshold Matter? YOLO11s on COCO](post:nms-iou-threshold-effect-on-accuracy)
