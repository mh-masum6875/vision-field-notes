---
title: "NVDEC Was Not Always Faster Than the CPU"
description: "ffmpeg decode with and without the NVIDIA decoder on a laptop RTX 3050: the Ryzen CPU won on H.264, the card won on H.265. One to eight streams."
category: "Edge Hardware and Deployment"
date: 2027-01-11
tags: [nvdec, ffmpeg, video-decoding, h265]
---

Hardware decoding sounds like a free win. On this laptop it depends on the codec.

## How I measured it

Twenty second test clips (500 frames) made with ffmpeg's `testsrc2`, decoded to null output, once plain and once with `-hwaccel cuda`. Several streams means several ffmpeg processes at once. Each figure is the median of three runs.

| Clip | Streams | CPU total FPS | NVDEC total FPS |
|---|---|---|---|
| 1080p h264 | 1 | 849 | 501 |
| 1080p h264 | 4 | 1027 | 635 |
| 1080p h264 | 8 | 1033 | 646 |
| 1080p h265 | 1 | 291 | 529 |
| 1080p h265 | 4 | 635 | 997 |
| 1080p h265 | 8 | 662 | 1029 |
| 4k h264 | 1 | 239 | 169 |
| 4k h264 | 4 | 255 | 177 |
| 4k h264 | 8 | 261 | 172 |
| 4k h265 | 1 | 140 | 220 |
| 4k h265 | 4 | 177 | 308 |
| 4k h265 | 8 | 176 | 311 |

![Bar chart: CPU ahead on H.264, NVDEC ahead on H.265, for four streams](img:nvdec-vs-cpu-video-decode-rtx-3050.png "500 frames per stream.")

For H.264 the CPU was faster at every stream count. For H.265, which costs the CPU more, NVDEC was ahead. In this setup decoded frames are copied back to system memory, which counts against the card. A pipeline that keeps frames on the GPU could do better, and I did not test that.

NVDEC still has a point when it loses on speed: it leaves the CPU free for the rest of your code.

## What I would do

Test with your own camera streams before deciding. For H.265 cameras try NVDEC first. See [hardware video decoding on edge devices](post:hardware-video-decoding-on-edge), [GStreamer, ffmpeg or OpenCV](post:gstreamer-ffmpeg-or-opencv) and [OpenCV decode speed for H.264 and H.265](post:opencv-video-decode-speed-h264-h265).

## Limits

Synthetic clips compress more easily than real scenes. One ffmpeg build and one driver.

## Raw numbers

The script is [month_gpu.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_gpu.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month), so you can check every figure here.
