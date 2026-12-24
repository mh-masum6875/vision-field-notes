---
title: "Computer Vision Glossary for Beginners: Key Terms in Plain English"
description: "A plain-English glossary of computer vision terms: detection, tracking, confidence, IoU, mAP, NMS, ONNX, FPS and more, each explained in one or two sentences with links to deeper guides."
category: "YOLO and Detection Basics"
date: 2027-01-20
updated: 2026-12-25
tags: [glossary, computer-vision, beginners, yolo, object-detection, tracking]
---

Computer vision papers and tutorials throw around short terms as if everyone knows them. This glossary explains the common ones in plain English, a few sentences each, with a link to a longer post where I have one. Skim it once, then come back when a word trips you up. If you are brand new, start with [What Is Computer Vision, Explained Simply](post:what-is-computer-vision-explained-simply).

The definitions of the quality measures follow the [Ultralytics performance metrics guide](https://docs.ultralytics.com/guides/yolo-performance-metrics/), and the task names follow the [Ultralytics tasks page](https://docs.ultralytics.com/tasks/).

## The tasks

- **Classification:** decide what is in the whole image. One label per image, such as "cat". See [Classification vs Detection vs Segmentation](post:classification-vs-detection-vs-segmentation).
- **Object detection:** find objects and draw a box around each one, with a label. This is what [YOLO](post:what-is-yolo) does.
- **Segmentation:** label every pixel, so you get the exact outline of an object instead of a box.
- **Tracking:** follow the same object across video frames and give it a stable ID. See [Object Tracking: ByteTrack Explained](post:object-tracking-bytetrack-explained). In Ultralytics, tracking is a mode that runs on top of a detection model.
- **Pose estimation:** find body joints such as shoulders, elbows and knees. See [Pose Estimation for Behaviour](post:pose-estimation-for-behaviour).
- **OCR:** read text from an image, such as a number plate. See [OCR in Video Pipelines](post:ocr-in-video-pipelines).

## The outputs

- **Bounding box:** a rectangle around an object, given as four numbers.
- **Class:** the label of the object, such as "person" or "car".
- **Confidence:** a score from 0 to 1 for how sure the model is. It is not a true probability, which [this post](post:detector-confidence-is-not-a-probability) explains.
- **Confidence threshold:** the cut-off you choose. Detections below it are thrown away. A high threshold gives fewer false alarms and more misses, a low one the opposite. See [Confidence Thresholds: Tuning a Detector](post:confidence-threshold-tuning).
- **Track ID:** the number a tracker gives to one object so you can count it once.

## Measuring quality

- **IoU (intersection over union):** how much a predicted box overlaps the true box. 1 is a perfect match, 0 is no overlap. See [IoU and Non-Maximum Suppression](post:iou-and-nms-explained).
- **Precision:** of everything the model reported, how much was right. A high precision means few false alarms.
- **Recall:** of everything that was really there, how much the model found. A high recall means few misses. You usually trade one against the other by moving the confidence threshold.
- **False positive:** the model reported something that is not there.
- **False negative:** the model missed something that is there.
- **mAP (mean average precision):** one number that summarises precision and recall across thresholds and classes. mAP50 counts a detection as correct when its IoU with the true box is at least 0.50. mAP50-95 averages over stricter IoU limits, so it rewards tighter boxes. Higher is better, but one number hides a lot. See [mAP, Precision and Recall](post:map-precision-recall-explained) and [What mAP Hides](post:what-map-hides).
- **Test set:** images the model never saw in training. Numbers on training images are flattering, see [Why Your Test Set Flatters You](post:why-your-test-set-flatters-you).

## Training

- **Dataset:** the labelled images you train on. Format matters, see [YOLO Dataset Format Explained](post:yolo-dataset-format-explained).
- **Annotation:** the act of drawing boxes and labels on images.
- **Epoch:** one full pass over the training data.
- **Overfitting:** the model memorises the training images and fails on new ones. See [Spotting Overfitting in Detection](post:spotting-overfitting-in-detection).
- **Transfer learning:** start from a model trained on a large dataset and adapt it to yours. See [Fine-Tuning YOLO](post:fine-tuning-yolo-transfer-learning).
- **Augmentation:** random flips, crops and colour changes that make the training data more varied.
- **Anchor-free:** a detector that predicts boxes directly from points in the image instead of starting from a fixed set of box shapes (anchors). Newer YOLO versions work this way, and it means fewer shapes to tune for your data. See [Anchor-Free vs Anchor-Based Detectors](post:anchor-free-vs-anchor-based-detectors).

## Running it

- **Inference:** using a trained model on new images or video. It is what your camera pipeline does all day, as opposed to training.
- **FPS:** frames per second the system can process. Real time usually means at least 15 to 30, though many analytics jobs need far less. See [How Many Frames per Second Does Your Analytics Need?](post:how-many-fps-does-analytics-need).
- **Latency:** the delay between a frame arriving and a result coming out. It is not the same as FPS. A system can process 30 frames per second and still be a second late, for example when it queues frames or processes them in batches. [Measuring FPS and Latency Correctly](post:measuring-fps-and-latency-correctly) explains how to time each one.
- **NMS (non-maximum suppression):** removes duplicate boxes so one object gets one box. It keeps the highest-scoring box and drops others that overlap it too much.
- **ONNX:** a common file format for models, so they can run in many tools. See [Export YOLO to ONNX](post:export-yolo-to-onnx) and [ONNX vs OpenVINO](post:onnx-vs-openvino).
- **Edge device:** a small computer near the camera, such as a Raspberry Pi or a Jetson, instead of a server. See [YOLO on Raspberry Pi 5](post:yolo-on-raspberry-pi-5).
- **Quantization:** shrinking a model to smaller numbers (for example 8-bit integers instead of 32-bit decimals) so it can run faster on weak hardware, usually with a small accuracy cost. It does not always speed things up. In my test, dynamic INT8 in ONNX Runtime made the file smaller but the model slower on a laptop CPU, see [Dynamic INT8 Quantization Was Slower on CPU](post:yolo-int8-dynamic-quantization-slower-on-cpu). The general idea is in [INT8 Quantization Explained](post:int8-quantization-explained).
- **ROI (region of interest):** the part of the frame you actually care about, such as the doorway. Cropping to it before inference saves compute, but the box coordinates then need to be mapped back. See [Crop to a Region of Interest Before Inference](post:crop-to-roi-before-inference).

## Tracking and counting

- **Tracker:** the part of the pipeline that links detections across frames into tracks. Common ones are ByteTrack and BoT-SORT, compared in [BoT-SORT vs ByteTrack](post:botsort-vs-bytetrack).
- **ID switch:** the tracker gives the same person a new ID, or moves an ID to another person. A switch is a common cause of double counting. See [Tracker ID Switches and Double Counting](post:tracker-id-switches-and-double-counting).
- **Re-identification (ReID):** recognising the same person again by how they look, for example after they leave one camera and appear in another. See [Multi-Camera Handover and ReID](post:multi-camera-handover-and-reid).
- **Line crossing:** counting when a tracked point passes from one side of a line to the other. See [People Counting with Line Crossing](post:people-counting-line-crossing).
- **Dwell time:** how long someone stays in a zone. See [Dwell Time in Video Analytics](post:dwell-time-in-video-analytics).

## Cameras and geometry

- **Calibration:** working out the properties of a camera and its lens, such as how much the lens bends straight lines, so that image positions can be turned into real-world positions. A knocked camera can quietly invalidate it. [Fisheye and 360 Camera Analytics](post:fisheye-and-360-camera-analytics) shows where it matters.
- **Homography:** a mapping that takes points on a flat surface, such as a floor, from the camera image to a top-down plan. With it you can measure distances or place a person on a map from a single camera, as long as the thing you are mapping really sits on that plane. I do not have a separate post on this yet.
- **Resolution and pixels on target:** how many pixels an object covers. A person who is only a few pixels tall is hard to detect whatever the model. See [How Many Pixels on Target](post:how-many-pixels-on-target-camera-distance-and-lens).

## Where to go next

Pick one project and learn the words as you meet them. [Computer Vision Project Ideas for Beginners](post:computer-vision-project-ideas-for-beginners) has starting points, and the free [CV Test Bench demo](https://mhmasum.dev/cv-test-bench/) lets you see detection and tracking on sample clips in your browser. Short explainers are on the [Easiest Tech YouTube channel](https://www.youtube.com/@easiesttech6875).
