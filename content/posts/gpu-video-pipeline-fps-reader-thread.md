---
title: "GPU Video Pipeline: Where the FPS Actually Goes"
description: "Decoding a 1080p file and running YOLO11 on an RTX 3050 gave 41 to 53 fps, not the 70 plus the forward pass suggests. A reader thread helped a little."
category: "Edge Hardware and Deployment"
date: 2027-01-28
tags: [pipeline, gpu, threading, fps]
---

A forward pass of 13 ms sounds like 75 frames per second. A real loop also reads, resizes and filters.

## How I measured it

A 1080p H.264 test clip read with OpenCV, `predict()` on every frame, first in one loop and then with a second thread reading into a small queue.

| Model and device | One thread (FPS) | Reader thread (FPS) |
|---|---|---|
| YOLO11n gpu | 44.3 | 44.4 |
| YOLO11n cpu | 20.0 | 20.9 |
| YOLO11s gpu | 47.0 | 52.5 |
| YOLO11s cpu | 11.3 | 11.8 |
| YOLO11m gpu | 41.2 | 45.0 |
| YOLO11m cpu | 4.8 | 4.9 |

![Bar chart of GPU pipeline FPS in the 40s and 50s with CPU far lower for larger models](img:gpu-video-pipeline-fps-reader-thread.png "End to end.")

Decoding and the steps around the model take a large share of each frame. The nano model was not faster than the small one here, which again shows that the model is not the limit on this card.

## What I would do

Time the whole loop before choosing a model. If the model is not the slow part, a bigger one may cost you nothing. See [profiling a pipeline](post:profiling-a-python-vision-pipeline), [the CPU threaded capture test](post:yolo-threaded-capture-pipeline-measured) and [GPU against CPU](post:laptop-rtx-3050-vs-cpu-yolo11-speed).

## Limits

The test clip has no real objects, so NMS had almost nothing to do. A busy scene will be slower.

## Raw numbers

The script is [month_gpu.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_gpu.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month), so you can check every figure here.
