---
title: "How Far Can You Compress JPEG Before YOLO Gets Worse?"
description: "Re-saving COCO images at lower JPEG quality: at 70 YOLO11s loses little, at 30 it drops to 0.37 AP and at 10 to 0.12. Full table inside."
category: "Video Analytics"
date: 2026-12-27
tags: [jpeg, compression, yolo11, accuracy]
---

Sending stills instead of full quality frames saves bandwidth and disk. The question is where the detector starts to pay for it.

## How I measured it

COCO val2017 is 5,000 everyday photographs with 80 labelled classes. For this test I used every fifth image, 1,000 in all, the standard YOLO11 weights, a 640 input and pycocotools for scoring. AP is the usual COCO average over IoU 0.5 to 0.95. AP50 only asks for 50% overlap. Each image was re-encoded with OpenCV at the given quality before detection.

| Images | YOLO11s AP | YOLO11s AP50 | YOLO11s small AP | YOLO11n AP |
|---|---|---|---|---|
| original | 0.458 | 0.626 | 0.303 | 0.390 |
| JPEG quality 90 | 0.454 | 0.624 | 0.297 | 0.387 |
| JPEG quality 70 | 0.435 | 0.608 | 0.261 | 0.376 |
| JPEG quality 50 | 0.413 | 0.582 | 0.234 | 0.361 |
| JPEG quality 30 | 0.369 | 0.526 | 0.197 | 0.328 |
| JPEG quality 20 | 0.286 | 0.424 | 0.130 | 0.269 |
| JPEG quality 10 | 0.124 | 0.197 | 0.063 | 0.124 |
| JPEG quality 5 | 0.024 | 0.042 | 0.012 | 0.027 |

![Bar chart showing AP holding up to JPEG quality 70 and collapsing below 30](img:jpeg-quality-effect-on-yolo-accuracy.png "1,000 COCO images.")

The curve has a knee. From the original to quality 70 the small model goes from 0.458 to 0.435. At 30 it is 0.369, and at 5 almost nothing is found. The nano model follows the same shape.

## What I would do

I would store evidence images at quality 70 or higher and never feed a detector anything below 50 without testing it. Video codecs behave differently from single JPEGs, so check [preprocessing mismatches](post:preprocessing-mismatches-that-cost-accuracy). See also [measuring latency correctly](post:measuring-fps-and-latency-correctly) and [what mAP hides](post:what-map-hides).

## Limits

COCO photos are not camera footage, and 1,000 of them is a sample. I would not read anything into a gap of a few thousandths. The numbers are for these weights and Ultralytics 8.4.214. The originals are already JPEG files, so this is a second round of compression.

## Raw numbers

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc), so you can check every figure here.

## Related reading

- [How Much Does Sensor Noise Hurt YOLO?](post:image-noise-effect-on-yolo-accuracy)
- [Blur and Motion Blur: How Fast YOLO Accuracy Falls](post:blur-and-motion-blur-yolo-accuracy)
