---
title: "JPEG vs PNG vs WebP in OpenCV: Speed and File Size"
description: "Saving detection snapshots? On 300 photos WebP was smaller than JPEG but took about 30 times longer to encode. PNG was the largest and slow too."
category: "Tools and Workflow"
date: 2027-01-17
tags: [opencv, jpeg, webp, png]
---

An alert system writes a picture every time something happens. The format decides how much disk it eats and how long the loop waits.

## How I measured it

300 photographs from COCO val2017, encoded and decoded in memory with OpenCV. PSNR compares the decoded image with the source.

| Format | Mean size (KB) | Encode (ms) | Decode (ms) | PSNR (dB) |
|---|---|---|---|---|
| JPEG 95 | 123.4 | 1.067 | 1.477 | 38.05 |
| JPEG 90 | 82.7 | 0.914 | 1.194 | 35.95 |
| JPEG 80 | 57.8 | 0.816 | 1.015 | 33.09 |
| JPEG 70 | 44.4 | 0.77 | 0.922 | 31.86 |
| PNG | 498.3 | 12.494 | 4.849 | lossless |
| WebP 80 | 47.1 | 27.773 | 3.829 | 34.34 |

![Bar chart of encode time, with WebP and PNG far above JPEG](img:jpeg-png-webp-speed-and-size-opencv.png "Median per image.")

At similar quality figures WebP 80 (47.1 KB, 34.34 dB) is smaller than JPEG 80 (57.8 KB, 33.09 dB). It also took 28 ms to encode against 0.8 ms.

## What I would do

Write JPEG inside the live loop. Convert to WebP later in a background job if disk matters. Keep PNG for masks and test fixtures that must be exact. See [large files with Git LFS and object storage](post:large-files-git-lfs-dvc-object-storage), [debug overlays](post:debug-overlays-that-help) and [compression and accuracy](post:video-compression-and-detection-accuracy).

## Limits

Photos already stored as JPEG, so sizes and PSNR differ from a raw camera frame. PSNR is a crude quality measure.

## Raw numbers

The script is [month_cpu.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_cpu.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month), so you can check every figure here.

## Related reading

- [Your Debug Overlay May Be Slower Than You Think](post:opencv-drawing-cost-boxes-labels)
