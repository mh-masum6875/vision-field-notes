---
title: "Does the NMS IoU Threshold Matter? YOLO11s on COCO"
description: "I swept the NMS IoU threshold from 0.3 to 0.9 and tried class-agnostic NMS. Accuracy moves only a little, except at the high end where duplicates pile up."
category: "YOLO and Detection Basics"
date: 2027-01-03
tags: [nms, iou, yolo11, accuracy]
---

Non-maximum suppression removes overlapping boxes for the same object. Its IoU threshold gets tuned a lot, so I checked how much there is to win.

## How I measured it

COCO val2017 is 5,000 everyday photographs with 80 labelled classes. For this test I used every fifth image, 1,000 in all, the standard YOLO11 weights, a 640 input and pycocotools for scoring. AP is the usual COCO average over IoU 0.5 to 0.95. AP50 only asks for 50% overlap. The `iou` argument was changed; 0.7 is the Ultralytics default.

| NMS IoU | AP | AP50 | AP75 |
|---|---|---|---|
| 0.3 | 0.442 | 0.616 | 0.474 |
| 0.45 | 0.451 | 0.629 | 0.482 |
| 0.6 | 0.456 | 0.629 | 0.490 |
| 0.7 | 0.458 | 0.626 | 0.497 |
| 0.8 | 0.457 | 0.616 | 0.501 |
| 0.9 | 0.444 | 0.588 | 0.489 |
| 0.7, class agnostic | 0.451 | 0.617 | 0.488 |

![Line chart: AP and AP50 are nearly flat from 0.45 to 0.7 and dip at 0.9](img:nms-iou-threshold-effect-on-accuracy.png "1,000 COCO images.")

Between 0.45 and 0.8 AP stays within 0.007. AP50 is best at the lower settings and AP75 at 0.8, because a high threshold keeps more candidate boxes, some of them duplicates and some of them better fitted. Class agnostic NMS was slightly worse here, since COCO has real overlaps between classes, such as a person on a bicycle.

## What I would do

Leave it at the default unless you can see duplicate boxes or merged neighbours on your own footage. For crowded scenes test a higher value, for duplicate counts a lower one. [IoU and NMS explained](post:iou-and-nms-explained) has the basics, [confidence threshold tuning](post:confidence-threshold-tuning) matters far more, and [NMS time cost](post:yolo-confidence-threshold-nms-cost) covers speed.

## Limits

COCO photos are not camera footage, and 1,000 of them is a sample. I would not read anything into a gap of a few thousandths. The numbers are for these weights and Ultralytics 8.4.214. AP is computed with a very low confidence threshold, which is not how you would run it live.

## Raw numbers

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc), so you can check every figure here.

## Related reading

- [Is augment=True Worth It? TTA Accuracy on COCO](post:test-time-augmentation-accuracy-on-coco)
