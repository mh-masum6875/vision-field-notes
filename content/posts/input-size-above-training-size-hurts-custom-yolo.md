---
title: "A Bigger Input Size Made My Custom YOLO Worse"
description: "A YOLO11s trained at 640 lost accuracy at 1280: AP50 fell from 0.81 to 0.62. Measured on a construction safety set, with tiling and per-class numbers."
category: "YOLO and Detection Basics"
date: 2027-01-05
tags: [yolo, input-size, imgsz, custom-training, accuracy]
---

Advice for a detector that misses things often starts with "raise imgsz". On my construction safety model that advice was wrong. Above the size it was trained at, accuracy went down, and at 1280 it went down a lot.

## What I measured

The model is a YOLO11s I fine-tuned at 640 pixels on the [Construction Safety dataset](https://universe.roboflow.com/roboflow-100/construction-safety-gsnvb) (part of Roboflow 100, CC BY 4.0), with five labels: person, helmet, vest, no-helmet and no-vest. The training code is in [workplace-safety-vision](https://github.com/mh-masum6875/workplace-safety-vision). I scored it with pycocotools on 209 images: the validation and test splits together.

Two warnings before the numbers. The validation split was used to pick the best checkpoint during training, so these scores are a little kinder than a clean test would be. And the publisher of the dataset stretched every image to a 640x640 square, which real camera footage is not.

## Results by input size

| Input size | AP50 | AP (0.5 to 0.95) | AP on small objects |
|---|---|---|---|
| 320 | 0.751 | 0.414 | 0.029 |
| 416 | 0.775 | 0.431 | 0.071 |
| 512 | 0.797 | 0.436 | 0.103 |
| 640 (training size) | 0.807 | 0.438 | 0.129 |
| 768 | 0.792 | 0.420 | 0.126 |
| 960 | 0.745 | 0.370 | 0.089 |
| 1280 | 0.617 | 0.279 | 0.084 |

![Bar chart of AP50 and AP for input sizes 320 to 1280; both peak at 640 and fall sharply at 960 and 1280](img:input-size-above-training-size-hurts-custom-yolo.png "Construction safety model, 209 images.")

640 was the best size. Going down to 320 cost little on AP50 (0.807 to 0.751), although small objects suffered badly (0.129 to 0.029). Going up to 1280 cost far more, and it did not even help small objects (0.084).

## Which labels suffered

| Label | AP50 at 320 | AP50 at 640 | AP50 at 1280 |
|---|---|---|---|
| person | 0.905 | 0.907 | 0.608 |
| helmet | 0.867 | 0.911 | 0.882 |
| vest | 0.901 | 0.871 | 0.671 |
| no-vest | 0.732 | 0.744 | 0.512 |
| no-helmet | 0.352 | 0.605 | 0.412 |

The person label is the clearest case: 0.905 at 320, 0.907 at 640 and 0.608 at 1280. People are the largest objects in these photos. At 1280 they are about twice as large, in pixels, as anything the model saw in training.

## Tiling did the same thing

I also cut each image into a 2x2 grid with some overlap, ran the model on every tile and on the whole image, and merged the boxes. Tiling is a normal way to find small objects, see [class imbalance and small objects](post:class-imbalance-and-small-objects). Here AP50 fell from 0.807 to 0.618, with person at 0.529.

My explanation is that both tricks enlarge objects beyond the range the model learned, and that large objects cut in half by a tile edge add wrong boxes. I have not tested that explanation on its own, so treat it as a likely guess.

## What to do with it

- Evaluate your model at the input sizes you are thinking of using, before changing `imgsz` in production.
- If you need a larger input, train at that size too.
- Try tiling on a labelled sample first. It helps when objects are tiny compared with the frame, which was not the case here.

For the speed side of the choice see [latency by input size](post:yolo-input-size-cpu-latency-measured) and [input resolution or model size](post:input-resolution-or-model-size).

## Limits

One model, one dataset of close-range daytime photos, already stretched to 640x640. A model trained with strong scale augmentation, or footage where people are very small in a wide frame, could behave differently.

## Run it yourself

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) with the dataset argument `ppe`, and each setting has its own JSON file in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc). It needs `ultralytics` and `pycocotools`.

## Summary

For this model the training size was the best test size. Bigger was slower and clearly worse.
