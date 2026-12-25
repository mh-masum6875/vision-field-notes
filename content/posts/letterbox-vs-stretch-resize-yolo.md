---
title: "Letterbox or Stretch? Measuring the Resize Choice for YOLO"
description: "Stretching images to 640x640 instead of letterboxing cost YOLO11s 0.016 AP on COCO, more on small objects. Square and rectangular padding compared too."
category: "YOLO and Detection Basics"
date: 2027-01-20
tags: [letterbox, preprocessing, resize, yolo11]
---

A wide frame has to be fitted to the model input. You can pad it, keeping shapes, or squash it. Hand written inference code often squashes.

## How I measured it

COCO val2017 is 5,000 everyday photographs with 80 labelled classes. For this test I used every fifth image, 1,000 in all, the standard YOLO11 weights, a 640 input and pycocotools for scoring. AP is the usual COCO average over IoU 0.5 to 0.95. AP50 only asks for 50% overlap. Ultralytics pads by default. For the stretch run I resized to 640x640 myself and scaled the boxes back.

| Fit | AP | AP50 | Small AP |
|---|---|---|---|
| rectangular padding | 0.458 | 0.626 | 0.303 |
| square padding | 0.463 | 0.631 | 0.304 |
| stretched | 0.442 | 0.602 | 0.265 |

![Bar chart with stretched input slightly lower than both padded versions](img:letterbox-vs-stretch-resize-yolo.png "1,000 COCO images.")

The loss is real but moderate. It is the kind of gap that gets blamed on the runtime after porting a model to another language or device.

## What I would do

Match the resize used in training. If the model was trained on stretched images, stretch at inference as well. See [preprocessing mismatches](post:preprocessing-mismatches-that-cost-accuracy), [preprocessing cost](post:yolo-preprocessing-cost-resize-and-decode) and [customer footage that does not match the demo](post:customer-footage-does-not-match-the-demo).

## Limits

COCO photos are not camera footage, and 1,000 of them is a sample. I would not read anything into a gap of a few thousandths. The numbers are for these weights and Ultralytics 8.4.214. Very wide frames are squashed more, and would likely lose more than these photos did.

## Raw numbers

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc), so you can check every figure here.

## Related reading

- [What max_det Does to YOLO Accuracy](post:max-det-effect-on-yolo-accuracy)
