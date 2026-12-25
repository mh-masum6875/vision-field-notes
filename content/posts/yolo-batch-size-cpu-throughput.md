---
title: "Does Batching Help YOLO on a CPU? Measured From Batch 1 to 16"
description: "YOLO11s in ONNX Runtime on a laptop CPU at batch 1, 2, 4, 8 and 16: time per image did not improve, it got slightly worse. Plus when batching does help."
category: "Edge Hardware and Deployment"
date: 2026-12-29
tags: [yolo, cpu, benchmark, batch-size, throughput, onnx-runtime, latency]
---

Batching several images into one forward pass is a standard way to raise throughput. On a GPU it often works. I wanted to know whether it helps YOLO on a plain CPU, because many small deployments have no GPU and someone always asks "should I batch the frames?" I timed one model at five batch sizes. The short answer on this laptop is no. Time per image did not improve and got slightly worse.

This is CPU only, one laptop, one model. It says nothing about GPUs.

## What I measured

- **Machine:** AMD Ryzen 5 4600H laptop, 6 cores and 12 threads, Windows 11, CPU only (the laptop's RTX 3050 was not used).
- **Software:** Ultralytics 8.4.214, ONNX Runtime 1.32.0, PyTorch 2.14.1 (CPU), OpenCV 5.0.0.
- **Model:** YOLO11s, stock weights, exported to ONNX at 640 x 640 with a dynamic batch dimension, so one file serves every batch size.
- **Runtime settings:** ONNX Runtime with 6 intra-op threads and 1 inter-op thread, CPU provider.
- **Method:** random input, forward pass only (no decoding, no NMS). Batch sizes 1, 2, 4, 8 and 16. For each, 3 warm-up runs and then 10 timed runs, repeated 3 times, so each median comes from only 10 runs. I report the best of the three medians, and I divide it by the batch size to get time per image.
- **Caveat:** this is a laptop and other programs were running, so absolute times moved between experiments hours apart. The same YOLO11s forward pass at 640 measured about 122 ms here and about 147 to 155 ms in other experiments of mine. Trust the ratios and the shape more than any single number.

## Results

![Bar chart of YOLO11s ONNX Runtime time per image by batch size on a Ryzen 5 4600H: 122 ms at batch 1, 126 ms at batch 2, 132 ms at batch 4, 137 ms at batch 8 and 134 ms at batch 16, which is 8.2, 7.9, 7.6, 7.3 and 7.4 images per second.](img:yolo-batch-size-cpu-throughput.png "Best median of three repeats divided by batch size; whiskers reach the worst repeat. One laptop, one model, CPU only.")

| Batch | Time per batch (ms) | Time per image (ms) | Images/s | Per image vs batch 1 |
|---|---|---|---|---|
| 1 | 122.0 | 122.0 | 8.2 | 1.00 |
| 2 | 251.8 | 125.9 | 7.9 | 1.03 |
| 4 | 528.2 | 132.1 | 7.6 | 1.08 |
| 8 | 1094.3 | 136.8 | 7.3 | 1.12 |
| 16 | 2148.8 | 134.3 | 7.4 | 1.10 |

Images per second is 1000 divided by the time per image. The last column is time per image divided by the batch 1 value.

## What it shows

**Batching did not make each image cheaper.** If batching helped, the time per image would fall as the batch grew. Here it rose from 122 ms at batch 1 to 126 ms at batch 2, 132 ms at batch 4 and 137 ms at batch 8. Throughput went the other way, from 8.2 images per second down to 7.3. That is about 11% fewer images per second at batch 8 than at batch 1.

**Batch 16 was not better than batch 8.** It came in at 134 ms per image, a little lower than batch 8, but the difference is smaller than the spread between repeats, so I would not call it a trend. The worst repeat at batch 8 was 1,307 ms against a best of 1,094 ms, and at batch 16 it was 2,698 ms against 2,149 ms. That is roughly 19% and 26% higher than the best run, so noise is large compared with the differences between batch sizes. The honest summary is that per-image time stayed roughly flat to slightly worse, and the 3% to 12% differences are small enough that I would not build a decision on any one of them.

**Batching has a latency cost.** A batch of 8 took about 1.1 seconds and a batch of 16 about 2.1 seconds to return. The first frame in the batch has to wait for the others to arrive and then wait for the whole pass. If you need a quick reaction per frame, a bigger batch makes that worse even when throughput is unchanged.

**I did not test why.** One likely explanation is that at batch 1 the 6 threads were already kept busy by the convolutions of a single 640 x 640 image, so a bigger batch had no idle capacity to fill and only made the memory buffers larger. That is a guess I did not test, for example by watching cache behaviour or by trying fewer threads.

## When batching does help

Batching pays off when the hardware has more parallel units than one input can use. That is the usual situation on a GPU. NVIDIA's TensorRT documentation, in its section on batching, says "larger batch sizes are almost always more efficient on the GPU" and that increasing the batch size generally improves total throughput ([source: NVIDIA TensorRT, Optimizing TensorRT Performance](https://docs.nvidia.com/deeplearning/tensorrt/10.x.x/performance/optimization.html)). My CPU result does not contradict that. It only shows that the same idea did not carry over to this CPU with ONNX Runtime. I did not test a GPU, so I cannot show you the GPU numbers myself.

For multi-stream systems on an accelerator, batching frames from different cameras is one of the main ways to use the device well. [Sharing one accelerator across many streams](post:sharing-one-accelerator-across-streams) covers how to schedule that, and [scaling to hundreds of camera streams](post:scaling-to-hundreds-of-camera-streams) shows where batching sits in the wider design.

## What to do with this

- **On a CPU, start with batch 1.** It gave the best time per image here and the lowest latency. If you have several streams, spend the effort on thread allocation instead: [how many CPU threads YOLO needs](post:yolo-cpu-threads-how-many) shows how one stream scales across cores.
- **If you want to batch anyway, measure it.** Export with a dynamic batch dimension and time your own sizes. A different CPU, a different runtime such as OpenVINO, or a different model may behave differently from this test.
- **Use the per-frame numbers for planning.** At about 120 to 150 ms per frame for YOLO11s at 640, one laptop like this handles a handful of frames per second in total. [How many FPS YOLO gets on a CPU](post:yolo-cpu-fps-measured-on-a-laptop) puts that in context.

## Limits of this test

It is CPU only: no GPU, no NPU. It is one model (YOLO11s), one input size (640), one ONNX Runtime thread setting (6), and a forward pass on random data with no preprocessing or NMS. Each median comes from 10 timed runs, which is few, and the run was disturbed by other programs. I did not test batch sizes between the ones listed, other runtimes, or larger thread counts with a batch. I measured no accuracy, and batching does not change what the model predicts anyway.

## Run it yourself

The script is [`week_suite.py`](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/week_suite.py) and the raw results are in [the results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_2026-12-25), file `batch_sizes.json`. It needs `ultralytics`, `onnxruntime`, `opencv-python` and `numpy`. It exports YOLO11s with `dynamic=True` and times batches of 1, 2, 4, 8 and 16.

## Summary

On a 6-core laptop CPU, YOLO11s in ONNX Runtime took about 122 ms per image at batch 1 and 134 to 137 ms per image at batches of 8 and 16, which is 8.2 images per second falling to 7.3 to 7.4. Batching did not help on this CPU, and it added waiting time. It is a different story on GPUs, where NVIDIA documents larger batches as generally more efficient, but I did not test one.

## Related reading

- [Best YOLO Batch Size on a 4 GB GPU](post:yolo-gpu-batch-size-4gb-vram)
