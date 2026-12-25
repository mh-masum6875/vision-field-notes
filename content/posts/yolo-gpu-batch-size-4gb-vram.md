---
title: "Best YOLO Batch Size on a 4 GB GPU"
description: "YOLO11 n, s and m at batch 1 to 32 on a 4 GB RTX 3050. Throughput flattens by batch 8, and YOLO11m FP32 at 32 runs at half speed as memory runs out."
category: "Edge Hardware and Deployment"
date: 2027-01-15
tags: [batch-size, gpu, vram, throughput]
---

Batching is how you serve several cameras from one card. Bigger batches add memory and delay, so it is worth knowing where the gain stops.

## How I measured it

Forward pass only on random 640 input, FP32 and FP16, median of 30 calls after warm-up, three repeats. Preprocessing and NMS are not included.

| Batch | n FP16 img/s | s FP16 img/s | m FP16 img/s | m FP32 img/s | m FP32 memory (MB) |
|---|---|---|---|---|---|
| 1 | 62.4 | 77.1 | 54.0 | 32.0 | 301 |
| 2 | 149.6 | 141.1 | 56.4 | 33.9 | 458 |
| 4 | 277.4 | 158.4 | 61.6 | 35.7 | 428 |
| 8 | 329.2 | 147.0 | 65.0 | 36.8 | 824 |
| 16 | 312.7 | 151.7 | 63.3 | 36.4 | 1539 |
| 32 | 316.3 | 151.3 | 63.0 | 18.7 | 2891 |

![Line chart of images per second levelling off after batch 4 to 8](img:yolo-gpu-batch-size-4gb-vram.png "FP16 forward pass.")

Most of the gain arrives by batch 4 or 8. Past that you only add delay: a batch of 32 YOLO11m frames takes 508 ms in FP16. The FP32 run at 32 took 1.7 seconds, with 2891 MB of tensors on a 4096 MB card. My guess is that it spilled into shared memory; it did not raise an out of memory error.

## What I would do

Pick the smallest batch that gets close to peak throughput, then check the delay it adds. Leave memory headroom for decoding and anything else on the card. See [sharing one accelerator across streams](post:sharing-one-accelerator-across-streams), [scaling to many cameras](post:scaling-to-hundreds-of-camera-streams) and [memory budgets on small boards](post:memory-budgets-on-small-boards).

## Limits

Card under PyTorch without TensorRT, and after it had warmed up. Batch 1 and 2 figures jumped around more than the larger ones.

## Raw numbers

The script is [month_gpu.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_gpu.py) and the JSON files it wrote are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month), so you can check every figure here.
