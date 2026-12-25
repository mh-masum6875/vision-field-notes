---
title: "Bigger imgsz Helps Small Objects and Hurts Large Ones"
description: "All of COCO val at eight input sizes. YOLO11s small object AP rises from 0.13 to 0.34 while large object AP falls after 640."
category: "YOLO and Detection Basics"
date: 2027-01-01
tags: [imgsz, input-size, yolo11, small-objects]
---

Raising `imgsz` is the standard answer to missed small objects. It does help them. It also has a cost that the single AP number hides until you split it by object size.

## How I measured it

COCO val2017 is 5,000 everyday photographs with 80 labelled classes. I ran all of them with the standard Ultralytics weights and scored with pycocotools. AP is the usual COCO average over IoU 0.5 to 0.95. AP50 only asks for 50% overlap. Only the `imgsz` argument changed.

| Input | s AP | s small | s medium | s large | n AP | n small |
|---|---|---|---|---|---|---|
| 320 | 0.368 | 0.133 | 0.406 | 0.613 | 0.284 | 0.068 |
| 416 | 0.411 | 0.186 | 0.455 | 0.631 | 0.331 | 0.113 |
| 512 | 0.437 | 0.231 | 0.488 | 0.638 | 0.361 | 0.149 |
| 640 | 0.457 | 0.278 | 0.502 | 0.625 | 0.387 | 0.195 |
| 768 | 0.466 | 0.303 | 0.519 | 0.614 | 0.393 | 0.225 |
| 896 | 0.462 | 0.313 | 0.520 | 0.578 | 0.388 | 0.240 |
| 1024 | 0.451 | 0.331 | 0.523 | 0.536 | 0.376 | 0.259 |
| 1280 | 0.411 | 0.343 | 0.506 | 0.422 | 0.337 | 0.274 |

![Line chart: small object AP rises with input size while large object AP falls above 640](img:yolo-input-size-vs-accuracy-on-coco.png "All 5,000 images.")

Overall AP for the small model peaks at 768 (0.466), barely above 640 (0.457), and then falls. Large object AP goes from 0.625 at 640 to 0.422 at 1280. The likely reason is that large objects become bigger than anything the model saw in training, though I have not tested that separately.

## What I would do

Pick the size from the objects you care about. If they are small in the frame, 768 to 1024 is worth a test. If they are large, 640 or below is better and faster. See [input resolution or model size](post:input-resolution-or-model-size), [latency by input size](post:yolo-input-size-cpu-latency-measured) and [pixels on target](post:how-many-pixels-on-target-camera-distance-and-lens).

## Limits

COCO has few very tiny objects compared with a wide-angle camera view. A model trained at a larger size would not show the same fall.

## Raw numbers

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc), so you can check every figure here.

## Related reading

- [A Bigger Input Size Made My Custom YOLO Worse](post:input-size-above-training-size-hurts-custom-yolo)
- [Tiling Helped Small Objects Slightly and Broke Large Ones](post:tiled-inference-on-coco-small-objects)
