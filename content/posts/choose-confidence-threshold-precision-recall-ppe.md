---
title: "How to Choose a YOLO Confidence Threshold From Data"
description: "Precision, recall, F1 and false box counts at thirteen confidence thresholds for a helmet and vest detector, and how to pick one for your use."
category: "YOLO and Detection Basics"
date: 2027-01-13
tags: [yolo, confidence-threshold, precision, recall, evaluation]
---

The default confidence threshold in Ultralytics prediction is 0.25. It is a default, not an answer. Here is the same detector scored at different thresholds, with the number of false boxes each one produces.

## What I measured

The model is a YOLO11s I fine-tuned at 640 pixels on the [Construction Safety dataset](https://universe.roboflow.com/roboflow-100/construction-safety-gsnvb) (part of Roboflow 100, CC BY 4.0), with five labels: person, helmet, vest, no-helmet and no-vest. The training code is in [workplace-safety-vision](https://github.com/mh-masum6875/workplace-safety-vision). I scored it with pycocotools on 209 images: the validation and test splits together.

Two warnings before the numbers. The validation split was used to pick the best checkpoint during training, so these scores are a little kinder than a clean test would be. And the publisher of the dataset stretched every image to a 640x640 square, which real camera footage is not.

A box counts as correct when it overlaps a labelled box of the same class with IoU of at least 0.5. See [IoU and non-maximum suppression](post:iou-and-nms-explained) if that term is new.

## Results

| Threshold | Precision | Recall | F1 | Boxes reported | False boxes |
|---|---|---|---|---|---|
| 0.1 | 0.693 | 0.918 | 0.790 | 1773 | 544 |
| 0.2 | 0.770 | 0.899 | 0.829 | 1563 | 360 |
| 0.25 | 0.797 | 0.889 | 0.841 | 1493 | 303 |
| 0.3 | 0.825 | 0.880 | 0.851 | 1427 | 250 |
| 0.4 | 0.867 | 0.854 | 0.861 | 1318 | 175 |
| 0.5 | 0.900 | 0.803 | 0.849 | 1193 | 119 |
| 0.6 | 0.923 | 0.714 | 0.805 | 1035 | 80 |
| 0.7 | 0.943 | 0.555 | 0.698 | 787 | 45 |
| 0.8 | 0.960 | 0.233 | 0.375 | 325 | 13 |

![Line chart: precision rises and recall falls as the confidence threshold goes up, with F1 highest near 0.4](img:choose-confidence-threshold-precision-recall-ppe.png "All five labels together, 209 images.")

F1, which balances precision and recall equally, was highest at 0.4 (0.861). For the person label alone the best F1 was at 0.5. At 0.25 the model reported 303 false boxes; at 0.4 it reported 175, and recall moved from 0.889 to 0.854.

## Which number should decide

It depends on what a mistake costs.

- If every alert goes to a person who has to check it, false boxes are the cost. A higher threshold such as 0.5 gave precision 0.900 with recall 0.803.
- If a miss is the expensive mistake, go lower and filter alerts in time instead, for example requiring the same finding over several frames. See [designing alert rules](post:designing-alert-rules).
- If you only need a summary count, F1 is a fair starting point.

A single threshold for all labels is often wrong. In this dataset the no-helmet label has far fewer training examples than the others, and its scores are much weaker, so it deserves its own threshold and its own check. A confidence score is also not a probability; see [why detector confidence is not a probability](post:detector-confidence-is-not-a-probability).

## What to do with it

1. Score your model on a labelled set from your own cameras.
2. Print this table for each label.
3. Pick the threshold from the cost of the two mistakes, then write down why.
4. Repeat after every retraining, because the scores shift.

For what the threshold does to speed, see [confidence threshold and NMS cost](post:yolo-confidence-threshold-nms-cost).

## Limits

These are photos, not video, and 209 of them. The best threshold for your site will differ, which is the point of the exercise.

## Run it yourself

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) with the dataset argument `ppe`, and each setting has its own JSON file in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc). It needs `ultralytics` and `pycocotools`.

## Summary

0.25 is where Ultralytics starts, not where you have to stay. For this model F1 peaked at 0.4.

## Related reading

- [YOLO Person Detection: Precision and Recall by Threshold](post:yolo-confidence-threshold-precision-recall-coco)
