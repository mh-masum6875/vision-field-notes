---
title: "YOLO vs RT-DETR: How to Choose a Real-Time Object Detector"
description: "YOLO vs RT-DETR compared on what the official docs state: NMS-free design, model sizes, speed claims and the checks to run on your own footage before you pick one."
category: "YOLO and Detection Basics"
date: 2026-12-02
updated: 2026-12-08
tags: [yolo, rt-detr, object-detection, nms, model-selection]
---

YOLO and RT-DETR are two families of real-time object detectors. YOLO models are convolutional networks that have been refined for years. RT-DETR is a transformer-based detector that aims to give DETR-style results at real-time speed. Both can be run through the Ultralytics package, which makes a side-by-side test easy.

This article compares them using what the Ultralytics documentation states, and shows how to decide on your own footage. It does not give benchmark numbers of its own, because the right answer depends on your hardware and data.

## What RT-DETR is

According to the Ultralytics documentation, RT-DETR is a vision-transformer-based real-time detector developed by Baidu. The original paper is titled "DETRs Beat YOLOs on Real-time Object Detection". Its design includes:

- An efficient hybrid encoder that processes multi-scale features.
- IoU-aware query selection, which chooses the initial object queries for the decoder.
- A DETR-style decoder that turns queries into boxes and confidence scores.

The feature most people notice is that it is **NMS-free**. A classic detector produces many overlapping boxes and then runs non-maximum suppression to remove duplicates (see [IoU and Non-Maximum Suppression, Explained with Examples](post:iou-and-nms-explained)). RT-DETR, like other DETR-style models, predicts a fixed set of boxes directly, so that step is not needed.

The documentation lists detection as the only supported task, and pretrained weights for two sizes, `rtdetr-l` and `rtdetr-x`.

```python
from ultralytics import RTDETR

model = RTDETR("rtdetr-l.pt")
results = model("path/to/image.jpg")
```

## What the newer YOLO models changed

Recent Ultralytics YOLO releases have moved towards the same idea. The YOLO26 documentation describes an optional end-to-end head that produces predictions without NMS, enabled with `nms=False`, and describes removing Distribution Focal Loss to simplify the detection head. YOLO26 comes in five sizes (n, s, m, l, x) and covers more tasks than RT-DETR, including segmentation, pose and oriented boxes.

So the old summary "YOLO needs NMS, RT-DETR does not" is no longer a clean split. Check the model page for the version you use.

## Numbers the documentation states

The Ultralytics pages give these figures, each with its own test conditions:

| Model | Stated figure | Conditions given |
|---|---|---|
| RT-DETR-L | 53.0% AP, 114 FPS | COCO val2017, T4 GPU |
| RT-DETR-X | 54.8% AP, 74 FPS | COCO val2017, T4 GPU |
| YOLO26 family | 40.9 to 57.5 mAP with NMS across n to x | COCO, 640 px; T4 TensorRT latency 1.7 to 11.8 ms, measured without NMS (`nms=False`, 40.1 to 56.9 mAP) |

These come from different pages and different setups, so do not subtract one from the other. The RT-DETR page also notes it performs best on accelerated backends such as CUDA with TensorRT, which matters if your target is a CPU or a small edge board.

## What to test on your own footage

A fair comparison uses your data and your hardware (see [Comparing Two Detectors Fairly](post:comparing-two-detectors-fairly)):

1. **Same data.** Run both on the same held-out video, split by video and not by frame (see [Train/Validation Split for Video Frames: Stop Data Leakage](post:train-val-test-split-video-frames)).
2. **Same input size and settings.** Set `imgsz` and confidence thresholds the same way, and remember that confidence scores are not directly comparable between models (see [Why a Detector's Confidence Is Not a Probability](post:detector-confidence-is-not-a-probability)).
3. **Your target hardware.** Measure latency on the device you will deploy to (see [Measuring FPS and Latency Correctly](post:measuring-fps-and-latency-correctly)), not only on a desktop GPU.
4. **Your metric.** Compare event-level results, such as missed alerts and false alarms, and not only mAP (see [Measuring Video Analytics by Events, Not Frames](post:evaluate-video-analytics-by-events)).
5. **Export and runtime.** Check that your export path supports the model on your platform (see [Export YOLO to ONNX and Run It with ONNX Runtime](post:export-yolo-to-onnx)).

## Which should you pick?

- If you need several tasks (detection plus segmentation or pose), or a range of small sizes for edge devices, the YOLO family covers more ground.
- If you have a GPU with TensorRT and want a NMS-free transformer detector to test, RT-DETR is worth a run.
- If you are unsure, run both on one day of your footage and decide from your own error counts.

## Summary

YOLO and RT-DETR are no longer separated by one clear difference: both now offer paths without NMS. Read the model page for the exact version, compare on your own video and hardware, and pick the one with the better error counts at the latency you can afford.

For the newer pairing with published numbers side by side, see [YOLO26 vs RF-DETR](post:yolo26-vs-rf-detr).

Primary reference: [Ultralytics RT-DETR page](https://docs.ultralytics.com/models/rtdetr/).
