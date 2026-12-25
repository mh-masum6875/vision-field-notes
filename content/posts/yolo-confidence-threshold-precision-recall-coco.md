---
title: "YOLO Person Detection: Precision and Recall by Threshold"
description: "YOLO11s on all COCO val images: at confidence 0.25 it finds 73% of labelled people at 84% precision. Every threshold listed."
category: "YOLO and Detection Basics"
date: 2027-01-13
tags: [confidence-threshold, person-detection, precision, recall]
---

People counting and intrusion alerts start with one question: at this threshold, how many people are missed and how many boxes are wrong?

## How I measured it

COCO val2017 is 5,000 everyday photographs with 80 labelled classes. I ran all of them with the standard Ultralytics weights and scored with pycocotools. AP is the usual COCO average over IoU 0.5 to 0.95. AP50 only asks for 50% overlap. A box counted as correct at IoU 0.5 or more with a labelled box. Crowd regions were ignored.

| Threshold | Precision | Recall | F1 | Wrong boxes |
|---|---|---|---|---|
| 0.05 | 0.522 | 0.856 | 0.648 | 8462 |
| 0.1 | 0.661 | 0.816 | 0.730 | 4506 |
| 0.2 | 0.803 | 0.754 | 0.777 | 1998 |
| 0.25 | 0.844 | 0.727 | 0.781 | 1449 |
| 0.3 | 0.875 | 0.699 | 0.777 | 1075 |
| 0.4 | 0.917 | 0.649 | 0.761 | 629 |
| 0.5 | 0.945 | 0.591 | 0.727 | 369 |
| 0.6 | 0.964 | 0.524 | 0.679 | 213 |
| 0.7 | 0.976 | 0.444 | 0.610 | 118 |
| 0.8 | 0.984 | 0.332 | 0.496 | 57 |

![Line chart of precision rising and recall falling for the person class as the threshold rises](img:yolo-confidence-threshold-precision-recall-coco.png "All 5,000 images.")

F1 was highest at 0.25. Raising the threshold from 0.25 to 0.5 cuts wrong boxes from 1449 to 369, and recall drops from 0.727 to 0.591. COCO labels many tiny, half hidden people, so recall here looks lower than it would on a close camera view.

## What I would do

Choose from the cost of a miss against a false alarm, then confirm it on your own footage over time, not single frames. See [confidence threshold tuning](post:confidence-threshold-tuning), [confidence is not a probability](post:detector-confidence-is-not-a-probability), [alert rules](post:designing-alert-rules) and [counting people with YOLO](post:count-people-with-yolo-and-opencv-beginner-guide).

## Limits

Photos, not video. COCO labelling misses some people, which can count a correct box as wrong.

## Raw numbers

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc), so you can check every figure here.

## Related reading

- [How to Choose a YOLO Confidence Threshold From Data](post:choose-confidence-threshold-precision-recall-ppe)
