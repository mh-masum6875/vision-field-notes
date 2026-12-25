---
title: "How Many 1080p Streams Can One Laptop CPU Decode?"
description: "A Ryzen 5 4600H topped out near 300 decoded 1080p H.264 frames per second in OpenCV, about 12 streams at 25 fps, with nothing left for detection."
category: "Edge Hardware and Deployment"
date: 2027-01-22
tags: [decoding, multi-camera, opencv, capacity]
---

Before asking how many cameras the model can serve, ask how many the machine can even decode.

## How I measured it

A 1080p H.264 test clip of 500 frames, read with `cv2.VideoCapture`, one thread per stream, all started together.

| Streams | Total FPS | FPS per stream |
|---|---|---|
| 1 | 225 | 225.1 |
| 2 | 285 | 142.6 |
| 4 | 302 | 75.5 |
| 6 | 302 | 50.4 |
| 8 | 302 | 37.8 |
| 12 | 301 | 25.1 |
| 16 | 303 | 18.9 |

![Line chart: total FPS flat near 300 from four streams on while per stream FPS falls](img:how-many-1080p-streams-can-a-cpu-decode.png "Six cores, twelve threads.")

Total throughput stops rising at about 302 frames per second from four streams on. At 12 streams each gets 25.1 fps, just enough for a 25 fps camera. At 16 they fall behind.

## What I would do

Budget decoding first. Use the camera's low resolution substream for detection, or decode in hardware. See [main stream or substream](post:main-stream-or-substream-for-analytics), [hardware decoding](post:hardware-video-decoding-on-edge) and [scaling to many streams](post:scaling-to-hundreds-of-camera-streams).

## Limits

A synthetic clip at about 6 Mbit/s. Real scenes, higher bitrates and network reading all change the ceiling.

## Raw numbers

The script is [month_cpu.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_cpu.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month), so you can check every figure here.
