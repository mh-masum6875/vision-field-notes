---
title: "YOLO in the Dark: Accuracy as Brightness Drops"
description: "Darkening COCO images to 25% barely moves YOLO11s AP. At 8% it falls to 0.34. Over-bright images hurt sooner than you might expect."
category: "Video Analytics"
date: 2027-01-17
tags: [low-light, exposure, yolo11, robustness]
---

How dark is too dark for a detector? I scaled the pixel values down and, separately, pushed them up.

## How I measured it

COCO val2017 is 5,000 everyday photographs with 80 labelled classes. For this test I used every fifth image, 1,000 in all, the standard YOLO11 weights, a 640 input and pycocotools for scoring. AP is the usual COCO average over IoU 0.5 to 0.95. AP50 only asks for 50% overlap. Darkening multiplies every pixel by a factor. Brightening adds a constant, which clips highlights to white.

## Darker

| Images | YOLO11s AP | YOLO11s AP50 | YOLO11s small AP | YOLO11n AP |
|---|---|---|---|---|
| original | 0.458 | 0.626 | 0.303 | 0.390 |
| 60% brightness | 0.457 | 0.625 | 0.301 | 0.391 |
| 40% | 0.454 | 0.620 | 0.293 | 0.385 |
| 25% | 0.443 | 0.608 | 0.281 | 0.371 |
| 15% | 0.417 | 0.577 | 0.245 | 0.339 |
| 8% | 0.345 | 0.484 | 0.171 | 0.263 |

![Bar chart: AP nearly flat until 25% brightness, then falling](img:low-light-and-overexposure-yolo-accuracy.png "1,000 COCO images.")

## Brighter

| Images | YOLO11s AP | YOLO11s AP50 | YOLO11s small AP | YOLO11n AP |
|---|---|---|---|---|
| original | 0.458 | 0.626 | 0.303 | 0.390 |
| +60 brightness | 0.445 | 0.614 | 0.275 | 0.372 |
| +120 brightness | 0.408 | 0.574 | 0.246 | 0.318 |

Darkness alone is surprisingly survivable. Clipping is not: adding 120 leaves 0.408, because detail lost to pure white cannot come back.

## What I would do

Do not judge a night scene by darkness alone. The trouble at night is the noise and blur that come with it. Avoid blown out areas by pointing cameras away from lamps and windows. See [exposure and gain](post:exposure-shutter-speed-and-gain-for-detection), [thermal cameras](post:thermal-cameras-for-detection), and [a night test set](post:night-and-bad-weather-test-set).

## Limits

COCO photos are not camera footage, and 1,000 of them is a sample. I would not read anything into a gap of a few thousandths. The numbers are for these weights and Ultralytics 8.4.214. A real dark frame is noisy as well as dim; this test keeps the two apart.

## Raw numbers

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc), so you can check every figure here.

## Related reading

- [What Blur, Noise and Darkness Do to a PPE Detector](post:what-image-damage-does-to-a-ppe-detector)
