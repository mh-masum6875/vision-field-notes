---
title: "Your Debug Overlay May Be Slower Than You Think"
description: "Drawing on a 1080p frame: 200 labelled boxes take about 5 ms, but blending a filled box per detection took 321 ms."
category: "Tools and Workflow"
date: 2027-01-19
tags: [opencv, drawing, performance, overlay]
---

Boxes and labels feel free. Mostly they are. One common effect is not.

## How I measured it

A 1920x1080 frame, random box positions, OpenCV drawing calls. Each time includes copying the frame first.

| Boxes | Copy only | Boxes | Boxes and labels | Anti-aliased | Blend per box |
|---|---|---|---|---|---|
| 1 | 1.43 | 1.464 | 1.511 | 1.519 | 4.49 |
| 10 | 1.428 | 1.545 | 1.661 | 1.943 | 18.754 |
| 50 | 1.424 | 1.92 | 2.385 | 3.721 | 82.028 |
| 200 | 1.402 | 3.249 | 4.876 | 9.941 | 321.273 | 

All times are in milliseconds.

![Bar chart of drawing time growing with box count, anti-aliased highest](img:opencv-drawing-cost-boxes-labels.png "1080p frame.")

The translucent fill is slow because `addWeighted` processes the whole frame, and I called it once for each box. Fifty boxes that way cost more than a nano model on a GPU.

## What I would do

If you want translucent boxes, draw them all on one overlay and blend once, or blend only the box region. Skip drawing entirely when nobody is watching. See [debug overlays that help](post:debug-overlays-that-help), [profiling a pipeline](post:profiling-a-python-vision-pipeline) and [zone intrusion and dwell time](post:zone-intrusion-and-dwell-time).

## Limits

One CPU and one OpenCV version. Font size and line width change the figures.

## Raw numbers

The script is [month_cpu.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_cpu.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month), so you can check every figure here.
