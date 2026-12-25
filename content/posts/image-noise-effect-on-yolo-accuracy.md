---
title: "How Much Does Sensor Noise Hurt YOLO?"
description: "Gaussian noise added to COCO images: sigma 10 costs little, sigma 40 halves YOLO11s AP from 0.46 to 0.23. Both model sizes tested."
category: "Video Analytics"
date: 2027-01-07
tags: [noise, night, yolo11, robustness]
---

Cameras raise the gain when light is poor, and gain means noise. I added it in controlled amounts to see when it starts to matter.

## How I measured it

COCO val2017 is 5,000 everyday photographs with 80 labelled classes. For this test I used every fifth image, 1,000 in all, the standard YOLO11 weights, a 640 input and pycocotools for scoring. AP is the usual COCO average over IoU 0.5 to 0.95. AP50 only asks for 50% overlap. Noise was Gaussian, added to pixel values on a 0 to 255 scale with a fixed random seed.

| Images | YOLO11s AP | YOLO11s AP50 | YOLO11s small AP | YOLO11n AP |
|---|---|---|---|---|
| original | 0.458 | 0.626 | 0.303 | 0.390 |
| noise sigma 5 | 0.451 | 0.618 | 0.297 | 0.383 |
| noise sigma 10 | 0.432 | 0.596 | 0.277 | 0.360 |
| noise sigma 20 | 0.374 | 0.525 | 0.202 | 0.298 |
| noise sigma 40 | 0.228 | 0.339 | 0.107 | 0.132 |

![Bar chart of AP falling as noise increases, sharply at sigma 40](img:image-noise-effect-on-yolo-accuracy.png "1,000 COCO images.")

Sigma 5 and 10 are close to harmless (0.451 and 0.432). The fall steepens after 20. The nano model loses a bigger share: it ends at 0.132 from 0.390.

## What I would do

Fix the light or the exposure before reaching for a bigger model. A slower shutter trades noise for blur, so test both on real footage. Read [exposure, shutter and gain](post:exposure-shutter-speed-and-gain-for-detection), [a night and bad weather test set](post:night-and-bad-weather-test-set) and [day and night switching](post:day-night-switching-ir-cut-filter).

## Limits

COCO photos are not camera footage, and 1,000 of them is a sample. I would not read anything into a gap of a few thousandths. The numbers are for these weights and Ultralytics 8.4.214. Real sensor noise is not exactly Gaussian, and camera noise reduction smears detail in its own way.

## Raw numbers

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc), so you can check every figure here.

## Related reading

- [What Blur, Noise and Darkness Do to a PPE Detector](post:what-image-damage-does-to-a-ppe-detector)
- [Blur and Motion Blur: How Fast YOLO Accuracy Falls](post:blur-and-motion-blur-yolo-accuracy)
- [YOLO in the Dark: Accuracy as Brightness Drops](post:low-light-and-overexposure-yolo-accuracy)
