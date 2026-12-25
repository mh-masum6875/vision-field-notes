---
title: "A Laptop GPU Is 20% Slower After One Minute of YOLO"
description: "Four minutes of continuous YOLO11m on an RTX 3050 laptop. Batch time rose from 92 to 115 ms as power draw fell from about 74 to 45 watts."
category: "Edge Hardware and Deployment"
date: 2027-01-07
tags: [thermal, gpu, benchmark, edge]
---

A short benchmark shows a laptop or a small box at its best. A camera system runs all day. I kept the card busy for four minutes and sampled it every five seconds.

## How I measured it

YOLO11m forward passes back to back, batch of 4 at 640, FP32. Temperature, clock and power came from `nvidia-smi`.

| Seconds | Median batch (ms) | Temperature (C) | Core clock (MHz) | Power (W) |
|---|---|---|---|---|
| 5 | 92.11 | 83 | 1890 | 73.58 |
| 30 | 99.3 | 85 | 1830 | 56.23 |
| 61 | 111.9 | 84 | 1807 | 45.44 |
| 122 | 111.9 | 86 | 1627 | 45.14 |
| 183 | 111.94 | 86 | 1237 | 43.44 |
| 238 | 115.1 | 87 | 1237 | 44.71 |

![Line chart of batch time rising in the first minute then holding flat while power settles near 45 watts](img:laptop-gpu-thermal-throttling-yolo.png "Sampled every 5 seconds.")

The fast numbers only last about the first minute. After that the batch time stays near 112 ms. The temperature sits in the mid to high 80s and the power draw settles far below where it started. I read that as the laptop limiting power to control heat, but I did not log the throttle reason flags, so treat the cause as a likely one.

## What I would do

Size hardware from the steady number, not the first one. Run at least five minutes, in the enclosure and at the room temperature you will deploy in. See [thermal throttling on edge devices](post:thermal-throttling-on-edge-devices), [power, cooling and storage](post:power-cooling-storage-edge-ai-box) and [measuring latency correctly](post:measuring-fps-and-latency-correctly).

## Limits

One laptop on a desk with its default fan profile. Another chassis will behave differently.

## Raw numbers

The script is [month_gpu.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_gpu.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month), so you can check every figure here.

## Related reading

- [Best YOLO Batch Size on a 4 GB GPU](post:yolo-gpu-batch-size-4gb-vram)
