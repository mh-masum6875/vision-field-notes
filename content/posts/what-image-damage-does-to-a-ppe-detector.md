---
title: "What Blur, Noise and Darkness Do to a PPE Detector"
description: "I damaged the test images of a helmet and vest detector 15 ways: JPEG, blur, darkness, noise, low resolution, grayscale. Scores per label."
category: "Video Analytics"
date: 2027-01-09
tags: [ppe, robustness, blur, low-light, yolo]
---

A safety camera does not get the clean photos a model was trained on. It gets compression, motion, dusk and sensor noise. I took one helmet and vest detector and damaged its test images in controlled steps to see which of these matters.

## What I measured

The model is a YOLO11s I fine-tuned at 640 pixels on the [Construction Safety dataset](https://universe.roboflow.com/roboflow-100/construction-safety-gsnvb) (part of Roboflow 100, CC BY 4.0), with five labels: person, helmet, vest, no-helmet and no-vest. The training code is in [workplace-safety-vision](https://github.com/mh-masum6875/workplace-safety-vision). I scored it with pycocotools on 209 images: the validation and test splits together.

Two warnings before the numbers. The validation split was used to pick the best checkpoint during training, so these scores are a little kinder than a clean test would be. And the publisher of the dataset stretched every image to a 640x640 square, which real camera footage is not.

Each kind of damage was applied to the image before the model saw it. The labels stayed the same. Blur is a Gaussian blur, noise is Gaussian noise added to pixel values, brightness is a straight multiply, and low resolution means shrinking the image and scaling it back up.

## Results

| Damage | AP50 | AP (0.5 to 0.95) | AP on small objects |
|---|---|---|---|
| none | 0.807 | 0.438 | 0.129 |
| JPEG quality 50 | 0.804 | 0.441 | 0.125 |
| JPEG quality 20 | 0.766 | 0.420 | 0.094 |
| JPEG quality 10 | 0.681 | 0.369 | 0.078 |
| blur, sigma 1 | 0.765 | 0.420 | 0.079 |
| blur, sigma 2 | 0.672 | 0.359 | 0.035 |
| blur, sigma 3 | 0.493 | 0.252 | 0.012 |
| brightness 40% | 0.796 | 0.427 | 0.132 |
| brightness 15% | 0.684 | 0.351 | 0.111 |
| brightness 8% | 0.377 | 0.185 | 0.040 |
| noise, sigma 10 | 0.772 | 0.411 | 0.107 |
| noise, sigma 20 | 0.610 | 0.317 | 0.071 |
| noise, sigma 40 | 0.164 | 0.081 | 0.028 |
| half resolution | 0.766 | 0.420 | 0.079 |
| quarter resolution | 0.680 | 0.367 | 0.034 |
| grayscale | 0.496 | 0.273 | 0.081 |

![Bar chart of AP50 for sixteen kinds of image damage, with heavy noise, very low light and grayscale far below the clean score](img:what-image-damage-does-to-a-ppe-detector.png "AP50 on 209 images.")

Three things stand out.

JPEG compression was mild until quality got very low. At quality 50 the score was the same as clean within noise (0.804 against 0.807).

Darkness was also tolerated down to a point. At 40% brightness AP50 was 0.796. At 8% it was 0.377. This is darkness without the noise a real camera adds at night, so real night footage will be worse.

Sensor noise was the harshest: sigma 40 left AP50 at 0.164.

## Which labels broke first

| Label | Clean | Blur 3 | Brightness 8% | Noise 40 | Grayscale |
|---|---|---|---|---|---|
| person | 0.907 | 0.637 | 0.672 | 0.242 | 0.860 |
| helmet | 0.911 | 0.656 | 0.614 | 0.293 | 0.852 |
| vest | 0.871 | 0.663 | 0.192 | 0.166 | 0.064 |
| no-vest | 0.744 | 0.333 | 0.234 | 0.053 | 0.330 |
| no-helmet | 0.605 | 0.178 | 0.172 | 0.064 | 0.372 |

Grayscale cost a lot (AP50 0.496), which makes sense for this job: high-visibility vests are recognised largely by colour. An infrared night camera produces grayscale pictures, so a vest model trained on daytime colour photos should be tested on infrared footage before anyone relies on it. See [day and night switching with an IR cut filter](post:day-night-switching-ir-cut-filter).

## What to do with it

- Check exposure and gain first. A short shutter with high gain swaps blur for noise; see [exposure, shutter speed and gain](post:exposure-shutter-speed-and-gain-for-detection).
- Do not worry about moderate JPEG compression for this kind of detector.
- If cameras switch to infrared, collect and label infrared frames.
- Add a check for a dirty or blurred camera, see [detecting a blocked or moved camera](post:detect-dirty-blocked-moved-camera).
- Put the damage you expect into training augmentation and measure again. I did not do that here.

## Limits

The damage is synthetic and applied one kind at a time. The source images are close-range photos. 209 images is a small set, so differences of a point or two mean little.

## Run it yourself

The script is [month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py) with the dataset argument `ppe`, and each setting has its own JSON file in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc). It needs `ultralytics` and `pycocotools`.

## Summary

For this detector: compression mild, moderate darkness tolerable, blur, heavy noise and loss of colour serious. Test your own model the same way; it takes a few minutes.

## Related reading

- [YOLO in the Dark: Accuracy as Brightness Drops](post:low-light-and-overexposure-yolo-accuracy)
