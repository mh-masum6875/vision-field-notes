---
title: "What max_det Does to YOLO Accuracy"
description: "Limiting YOLO11s to 10 boxes per image cut AP from 0.458 to 0.408 on COCO. At 100 boxes there was nothing left to gain from 300."
category: "YOLO and Detection Basics"
date: 2027-01-21
tags: [max-det, yolo11, inference, settings]
---

`max_det` caps how many boxes come out of one image. It is easy to set low and forget.

## How I measured it

COCO val2017 is 5,000 everyday photographs with 80 labelled classes. For this test I used every fifth image, 1,000 in all, the standard YOLO11 weights, a 640 input and pycocotools for scoring. AP is the usual COCO average over IoU 0.5 to 0.95. AP50 only asks for 50% overlap. Only `max_det` changed. The confidence threshold was 0.001, as usual for scoring.

| max_det | AP | AP50 | Small AP |
|---|---|---|---|
| 10 | 0.408 | 0.537 | 0.228 |
| 30 | 0.448 | 0.607 | 0.286 |
| 100 | 0.457 | 0.624 | 0.301 |
| 300 | 0.458 | 0.626 | 0.303 |

![Bar chart of AP rising from 10 to 100 boxes then flat](img:max-det-effect-on-yolo-accuracy.png "1,000 COCO images.")

## Classes that lose at 10

| Class | 300 boxes AP | 10 boxes AP |
|---|---|---|
| donut | 0.589 | 0.438 |
| carrot | 0.380 | 0.231 |
| motorcycle | 0.518 | 0.369 |
| cake | 0.544 | 0.416 |
| pizza | 0.535 | 0.418 |
| bicycle | 0.370 | 0.255 |

The classes that appear many at a time are the ones cut. At a live threshold such as 0.25 there are far fewer boxes, so the effect would be smaller unless the scene is crowded.

## What I would do

Set the cap well above the busiest scene you expect. For crowds or shelves, check how often the cap is reached and log it. See [the max_det default change](post:ultralytics-max-det-1000-retina-masks-default-change), [counting lines](post:people-counting-line-crossing) and [evaluating by events](post:evaluate-video-analytics-by-events).

## Limits

COCO photos are not camera footage, and 1,000 of them is a sample. I would not read anything into a gap of a few thousandths. The numbers are for these weights and Ultralytics 8.4.214.

## Raw numbers

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc), so you can check every figure here.

## Related reading

- [IoU and Non-Maximum Suppression, Explained with Examples](post:iou-and-nms-explained)
- [Does a Low Confidence Threshold Slow YOLO Down? NMS Cost Measured](post:yolo-confidence-threshold-nms-cost)
