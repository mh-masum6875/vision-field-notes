---
title: "YOLO26 vs RF-DETR: Accuracy, Latency and Licence Compared"
description: "YOLO26 vs RF-DETR side by side: published COCO accuracy, T4 latency, parameter counts and licences for each size, and how to decide which to test first."
category: "YOLO and Detection Basics"
date: 2026-12-07
updated: 2026-12-08
tags: [yolo26, rf-detr, object-detection, model-comparison, licensing]
---

Short answer: on Roboflow's published benchmark, RF-DETR scores higher than YOLO26 at a similar GPU latency, while YOLO26 has far fewer parameters in the small sizes. RF-DETR Nano to Large are Apache 2.0, and YOLO26 is AGPL-3.0 unless you buy an Enterprise licence. Which one suits you depends on your hardware, your data and your licence needs.

I have not run my own benchmark for this article. The numbers below are published figures, and I say who published each one.

## The numbers side by side

These rows come from the [RF-DETR benchmarks page](https://rfdetr.roboflow.com/latest/learn/benchmarks/), which measures both families the same way: NVIDIA T4, TensorRT 10.4, FP16, batch size 1, accuracy on the 5,000 images of COCO val2017. Keep in mind that Roboflow makes RF-DETR, so this is a vendor's comparison.

| Model | Input | COCO AP50 | COCO AP50:95 | Latency (ms) | Params (M) | Licence |
|---|---|---|---|---|---|---|
| YOLO26n | 640 | 55.8 | 40.3 | 1.7 | 2.6 | AGPL-3.0 |
| RF-DETR Nano | 384 | 67.6 | 48.4 | 2.3 | 30.5 | Apache 2.0 |
| YOLO26s | 640 | 64.3 | 47.7 | 2.6 | 9.4 | AGPL-3.0 |
| RF-DETR Small | 512 | 72.1 | 53.0 | 3.5 | 32.1 | Apache 2.0 |
| YOLO26m | 640 | 69.7 | 52.5 | 4.4 | 20.1 | AGPL-3.0 |
| RF-DETR Medium | 576 | 73.6 | 54.7 | 4.4 | 33.7 | Apache 2.0 |
| YOLO26l | 640 | 71.1 | 54.1 | 5.7 | 25.3 | AGPL-3.0 |
| RF-DETR Large | 704 | 75.1 | 56.5 | 6.8 | 33.9 | Apache 2.0 |
| YOLO26x | 640 | 74.0 | 56.9 | 9.6 | 56.9 | AGPL-3.0 |

RF-DETR also has Atto, Femto, Pico, XL and 2XL sizes. Those are under the PML 1.0 licence, not Apache 2.0, so check them separately.

![Line chart of COCO AP50:95 against latency in milliseconds for YOLO26 n to x and RF-DETR Nano to Large, using Roboflow's published figures. The RF-DETR line sits above the YOLO26 line.](img:yolo26-vs-rf-detr-accuracy-latency.png "The same table as a picture. These are Roboflow's published figures, not my own test.")

## Do the two vendors agree about YOLO26?

Roughly. The [Ultralytics YOLO26 page](https://docs.ultralytics.com/models/yolo26/) reports 40.9, 48.6, 53.1, 55.0 and 57.5 mAP50-95 for n to x, and 40.1 to 56.9 for the end-to-end (NMS-free) head. Roboflow's figures are close to the end-to-end column. Latency differs more at the large end: Ultralytics lists 11.8 ms for YOLO26x on a T4, Roboflow measured 9.6 ms. Different setups give different numbers, which is why you should not mix rows from two sources in one table.

## What the table does not tell you

**CPU speed.** The RF-DETR page gives no CPU latency. Ultralytics publishes CPU ONNX times for YOLO26 (38.9 ms for nano up to 525.8 ms for extra large) without naming the CPU on that table. If you deploy without a GPU, time both on your own machine.

**Your edge device.** A T4 is a data centre GPU. The order of models can change on a Jetson or a small accelerator, especially for transformer-based detectors whose operators may not all be supported.

**Your classes.** COCO ranks models on 80 everyday classes. After fine-tuning on a few thousand images of your own, the gap may shrink or grow. Roboflow also reports an average over 100 smaller datasets (RF100VL), where RF-DETR stays ahead, but that is still not your data.

**Memory.** RF-DETR Nano has about twelve times the parameters of YOLO26n. On a board with little RAM that matters even when latency looks close.

## Licence, before anything else

If you ship a product or sell a service, read the licence first. Apache 2.0 lets you use the model in closed-source work with attribution. AGPL-3.0 asks you to publish your source in many commercial situations, or to buy an Enterprise licence. I explain the practical cases in [YOLO licences explained](post:yolo-licenses-explained). This is not legal advice.

## Which should you test first?

- Closed-source commercial product with a GPU: start with RF-DETR Small or Medium.
- CPU only, or a very small board: start with YOLO26n.
- You already have an Ultralytics pipeline that works and an Enterprise or open-source licence: stay, and only switch if a test on your footage shows a clear gain.
- Student or research project: try both. It makes a good project on its own.

Whatever you pick, use the same images, the same resolution policy and the same matching rules for both. [Comparing two detectors fairly](post:comparing-two-detectors-fairly) walks through that. If you are also looking at the older real-time transformer from Baidu, see [YOLO vs RT-DETR](post:yolo-vs-rt-detr).

## Sources

- [RF-DETR benchmarks](https://rfdetr.roboflow.com/latest/learn/benchmarks/), Roboflow, read 7 December 2026
- [YOLO26 model page](https://docs.ultralytics.com/models/yolo26/), Ultralytics, read 7 December 2026

Related comparisons: [YOLO vs RT-DETR](post:yolo-vs-rt-detr) and [what changed from YOLO11 to YOLO26](post:yolo11-vs-yolo26-what-changed).
