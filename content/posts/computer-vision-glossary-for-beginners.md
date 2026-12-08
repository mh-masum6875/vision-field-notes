---
title: "Computer Vision Glossary for Beginners: 30 Terms in Plain English"
description: "A plain-English glossary of 30 computer vision terms: detection, tracking, confidence, IoU, mAP, NMS, ONNX, FPS and more, each explained in one or two sentences with links to deeper guides."
category: "YOLO and Detection Basics"
date: 2027-01-20
tags: [glossary, computer-vision, beginners, yolo, object-detection, tracking]
---

Computer vision papers and tutorials throw around short terms as if everyone knows them. This glossary explains thirty of them in plain English. Skim it once, then come back when a word trips you up. If you are brand new, start with [What Is Computer Vision, Explained Simply](post:what-is-computer-vision-explained-simply).

## The tasks

- **Classification:** decide what is in the whole image. One label per image, such as "cat".
- **Object detection:** find objects and draw a box around each one, with a label. This is what [YOLO](post:what-is-yolo) does.
- **Segmentation:** label every pixel, so you get the exact outline of an object instead of a box.
- **Tracking:** follow the same object across video frames and give it a stable ID. See [Object Tracking: ByteTrack Explained](post:object-tracking-bytetrack-explained).
- **Pose estimation:** find body joints such as shoulders, elbows and knees.
- **OCR:** read text from an image, such as a number plate.

## The outputs

- **Bounding box:** a rectangle around an object, given as four numbers.
- **Class:** the label of the object, such as "person" or "car".
- **Confidence:** a score from 0 to 1 for how sure the model is. It is not a true probability, which [this post](post:detector-confidence-is-not-a-probability) explains.
- **Threshold:** the cut-off you choose. Detections below it are thrown away.
- **Track ID:** the number a tracker gives to one object so you can count it once.

## Measuring quality

- **IoU (intersection over union):** how much a predicted box overlaps the true box. 1 is a perfect match, 0 is no overlap.
- **Precision:** of everything the model reported, how much was right.
- **Recall:** of everything that was really there, how much the model found.
- **False positive:** the model reported something that is not there.
- **False negative:** the model missed something that is there.
- **mAP:** one number that summarises precision and recall across thresholds. Higher is better.
- **Test set:** images the model never saw in training. Numbers on training images are flattering, see [Why Your Test Set Flatters You](post:why-your-test-set-flatters-you).

## Training

- **Dataset:** the labelled images you train on. Format matters, see [YOLO Dataset Format Explained](post:yolo-dataset-format-explained).
- **Annotation:** the act of drawing boxes and labels on images.
- **Epoch:** one full pass over the training data.
- **Overfitting:** the model memorises the training images and fails on new ones.
- **Transfer learning:** start from a model trained on a large dataset and adapt it to yours. See [Fine-Tuning YOLO](post:fine-tuning-yolo-transfer-learning).
- **Augmentation:** random flips, crops and colour changes that make the training data more varied.

## Running it

- **Inference:** using a trained model on new images or video.
- **FPS:** frames per second the system can process. Real time usually means at least 15 to 30.
- **Latency:** the delay between a frame arriving and a result coming out.
- **NMS (non-maximum suppression):** removes duplicate boxes so one object gets one box.
- **ONNX:** a common file format for models, so they can run in many tools. See [Export YOLO to ONNX](post:export-yolo-to-onnx).
- **Edge device:** a small computer near the camera, such as a Raspberry Pi or a Jetson, instead of a server. See [YOLO on Raspberry Pi 5](post:yolo-on-raspberry-pi-5).
- **Quantization:** shrinking a model to smaller numbers so it runs faster on weak hardware, usually with a small accuracy cost.

## Where to go next

Pick one project and learn the words as you meet them. [Computer Vision Project Ideas for Beginners](post:computer-vision-project-ideas-for-beginners) has starting points, and the free [CV Test Bench demo](https://mhmasum.dev/cv-test-bench/) lets you see detection and tracking on sample clips in your browser. Short explainers are on the [Easiest Tech YouTube channel](https://www.youtube.com/@easiesttech6875).
