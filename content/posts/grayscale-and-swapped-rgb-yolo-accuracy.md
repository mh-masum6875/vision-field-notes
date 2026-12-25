---
title: "What a BGR and RGB Mix-up Costs a YOLO Model"
description: "Swapped colour channels drop YOLO11s AP from 0.46 to 0.42 without any error message. Grayscale gives 0.42. Food classes suffer most."
category: "YOLO and Detection Basics"
date: 2027-01-09
tags: [opencv, preprocessing, colour, bug]
---

OpenCV loads images as BGR. Many libraries expect RGB. Mix them up and the code still runs, still draws boxes and is quietly worse. I measured how much worse.

## How I measured it

COCO val2017 is 5,000 everyday photographs with 80 labelled classes. For this test I used every fifth image, 1,000 in all, the standard YOLO11 weights, a 640 input and pycocotools for scoring. AP is the usual COCO average over IoU 0.5 to 0.95. AP50 only asks for 50% overlap. For the swap I reversed the channel order before calling `predict()`. For grayscale I converted to one channel and back to three.

| Input | AP | AP50 | Small AP |
|---|---|---|---|
| correct colour | 0.458 | 0.626 | 0.303 |
| channels swapped | 0.421 | 0.579 | 0.260 |
| grayscale | 0.422 | 0.582 | 0.241 |

![Bar chart comparing correct colour, swapped channels and grayscale](img:grayscale-and-swapped-rgb-yolo-accuracy.png "1,000 COCO images.")

## Classes hit hardest by the swap

| Class | Correct AP | Swapped AP |
|---|---|---|
| carrot | 0.380 | 0.050 |
| pizza | 0.535 | 0.255 |
| sandwich | 0.490 | 0.211 |
| donut | 0.589 | 0.356 |
| cake | 0.544 | 0.355 |
| apple | 0.191 | 0.037 |

The average hides how uneven this is. Objects recognised by colour, mostly food, lose most of their score while others barely move. A quick visual check on a few people and cars can easily miss the bug.

## What I would do

Compare your pipeline's output on a saved image with a plain `predict()` on the same file. If the scores differ, look at channel order and resizing first. See [preprocessing mismatches](post:preprocessing-mismatches-that-cost-accuracy), [OpenCV essentials](post:opencv-essentials-for-cv-engineers) and [regression tests for vision pipelines](post:regression-tests-for-vision-pipelines).

## Limits

COCO photos are not camera footage, and 1,000 of them is a sample. I would not read anything into a gap of a few thousandths. The numbers are for these weights and Ultralytics 8.4.214. An infrared night image is not the same as a converted grayscale photo.

## Raw numbers

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc), so you can check every figure here.

## Related reading

- [Which OpenCV Resize Interpolation Should Feed YOLO?](post:resize-interpolation-effect-on-yolo)
