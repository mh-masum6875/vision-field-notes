---
title: "Tiling Helped Small Objects Slightly and Broke Large Ones"
description: "Tiled inference on 1,000 COCO images: small object AP edged up from 0.303 to 0.317 while overall AP fell from 0.46 to 0.33."
category: "YOLO and Detection Basics"
date: 2027-01-16
tags: [tiling, sahi, small-objects, yolo11]
---

Cutting a frame into tiles makes small objects bigger for the model. It is a popular fix. On ordinary photos it is not a free one.

## How I measured it

COCO val2017 is 5,000 everyday photographs with 80 labelled classes. For this test I used every fifth image, 1,000 in all, the standard YOLO11 weights, a 640 input and pycocotools for scoring. AP is the usual COCO average over IoU 0.5 to 0.95. AP50 only asks for 50% overlap. Tiles overlapped by 20%, each was run at 640, and all boxes were merged with NMS at 0.6. This is my own simple tiler, not the SAHI library.

| Method | AP | AP50 | Small | Large |
|---|---|---|---|---|
| whole image | 0.458 | 0.626 | 0.303 | 0.669 |
| 2x2 tiles plus whole | 0.327 | 0.480 | 0.317 | 0.455 |
| 3x3 tiles plus whole | 0.306 | 0.446 | 0.288 | 0.459 |
| 2x2 tiles only | 0.228 | 0.393 | 0.301 | 0.218 |

![Bar chart: overall AP much lower with tiling, small object AP only slightly higher](img:tiled-inference-on-coco-small-objects.png "1,000 COCO images.")

## Classes that suffered

| Class | Whole AP | 2x2 AP |
|---|---|---|
| train | 0.786 | 0.253 |
| bear | 0.721 | 0.305 |
| giraffe | 0.674 | 0.272 |
| elephant | 0.695 | 0.297 |
| zebra | 0.650 | 0.323 |
| bus | 0.746 | 0.420 |

Large objects get cut by tile edges and produce partial boxes, and the merge does not remove them because a part overlaps the whole only a little. A better merge rule would reduce this. It would be a different experiment.

## What I would do

Use tiling when objects are truly tiny in a large frame, such as distant people in a 4K view, and measure it on labelled frames from that camera. See [pixels on target](post:how-many-pixels-on-target-camera-distance-and-lens), [class imbalance and small objects](post:class-imbalance-and-small-objects) and [main stream or substream](post:main-stream-or-substream-for-analytics).

## Limits

COCO photos are not camera footage, and 1,000 of them is a sample. I would not read anything into a gap of a few thousandths. The numbers are for these weights and Ultralytics 8.4.214. COCO images are small, so this is not the case tiling was designed for.

## Raw numbers

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc), so you can check every figure here.

## Related reading

- [A Sideways Camera Cuts YOLO Accuracy by More Than Half](post:rotated-camera-yolo-accuracy)
