---
title: "YOLO11n, s, m and l on a CPU: Measured Latency and Size"
description: "YOLO11n, s, m and l timed in ONNX Runtime on a 6-core laptop CPU: 68, 154, 376 and 489 ms per frame, file sizes, parameters and what the ratios mean."
category: "Edge Hardware and Deployment"
date: 2026-12-28
tags: [yolo, cpu, benchmark, model-size, onnx-runtime, latency, yolo11]
---

When you pick a YOLO size for a CPU, the usual advice is "n is fast, l is slow." That is true but it does not tell you how much slower. So I timed four sizes of YOLO11 on one laptop and worked out the ratios. The ratios are the useful part, because they carry over to other machines better than the millisecond values do.

This is one laptop with other programs running, so read it as a worked example. The script is in the blog's repository and you can run it on your own hardware.

## What I measured

- **Machine:** AMD Ryzen 5 4600H (6 cores, 12 threads), Windows 11, no GPU used.
- **Software:** Ultralytics 8.4.214, ONNX Runtime 1.32.0, PyTorch 2.14.1 (used only to export and count parameters), OpenCV 5.0.0.
- **Models:** stock YOLO11n, s, m and l weights, exported to ONNX (opset 17) at 640 x 640, batch 1. See [how to export YOLO to ONNX](post:export-yolo-to-onnx).
- **Runtime settings:** ONNX Runtime on the CPU provider, 6 intra-op threads, 1 inter-op thread.
- **Method:** random input, forward pass only, so no image decoding, no resize and no NMS. For each model: 5 warm-up runs, then 30 timed runs, repeated 3 times. The table gives the median of the best repeat. I also kept the median of the worst repeat and the 95th percentile of all 90 runs.

Absolute times on this laptop moved between experiments. Other programs were running, and the same YOLO11s ONNX forward pass at 640 measured about 122 ms in one experiment and about 147 to 155 ms in others. So trust ratios and shapes more than single numbers.

## Results

![Bar chart of median ONNX Runtime latency at 640 on 6 threads: YOLO11n 68 ms, 11s 154 ms (2.3 times n), 11m 376 ms (5.6 times) and 11l 489 ms (7.2 times), with whiskers up to the worst repeat.](img:yolo11-n-s-m-l-cpu-latency-measured.png "Best median of three repeats; the whisker reaches the worst repeat. One laptop, forward pass only.")

| Model | ONNX file (MB) | Parameters (M) | Best median (ms) | Worst repeat (ms) | 95th percentile (ms) | Ratio to n |
|---|---|---|---|---|---|---|
| YOLO11n | 10.2 | 2.6 | 67.8 | 75.8 | 103.9 | 1.0 |
| YOLO11s | 36.3 | 9.5 | 153.7 | 159.1 | 195.9 | 2.3 |
| YOLO11m | 76.9 | 20.1 | 376.3 | 412.5 | 615.9 | 5.6 |
| YOLO11l | 97.0 | 25.4 | 489.4 | 532.2 | 714.4 | 7.2 |

Ratios of the best medians, rounded: n : s : m : l is 1 : 2.3 : 5.6 : 7.2. Step by step, s is 2.3 times n, m is 2.4 times s, and l is 1.3 times m.

As frames per second for the model alone, that is about 14.8 for n, 6.5 for s, 2.7 for m and 2.0 for l. These are not end-to-end numbers. Decoding, resizing and NMS come on top, as in [how many FPS YOLO gets on a CPU](post:yolo-cpu-fps-measured-on-a-laptop).

## What it shows

**Latency does not grow in even steps.** Going from n to s costs a factor of 2.3, and from s to m another 2.4, but from m to l only 1.3. If you only had n, s and m you might have guessed l would be close to 900 ms. It was 489 ms. I did not investigate why the last step is smaller, so I will not offer a reason. It could be the architecture, the way the work is spread over 6 threads, or run-to-run noise on this machine.

**Parameters and latency do not move together exactly.** Parameter counts relative to n are 3.7 for s, 7.7 for m and 9.8 for l. Latency relative to n is 2.3, 5.6 and 7.2. So latency grew more slowly than parameters here. Parameters track file size closely (the ONNX files are close to 4 bytes per parameter, which fits 32-bit weights) but they are only a loose guide to time.

**File size is simple.** 10, 36, 77 and 97 MB. That matters for downloads and updates (see [updating models on edge devices](post:updating-models-on-edge-devices)) but it is a small cost next to the time per frame.

**Spread grows with the model.** The worst repeat was 12% slower than the best for n, 4% for s, 10% for m and 9% for l. The 95th percentile is the more honest number if you care about slow frames: 104 ms for n against a median of 68, and 714 ms for l against 489. A median alone hides that.

**The candidate count did not change.** On the bus.jpg picture the number of raw candidate boxes above 0.25 confidence, before NMS, was 52, 49, 50 and 50. This is only a rough sanity check that the exports produced sensible outputs. It says nothing about accuracy, and I did not measure accuracy or mAP in this test.

## What to do with this

- **Pick from the budget, not from the name.** Take your target frame rate and subtract everything else in the loop. If the model gets 100 ms per frame, only n fits on this laptop at 640 (68 ms). If it gets 200 ms, s fits (154 ms). m and l need a budget of about half a second.
- **Use the ratios to move to your hardware.** Time one model on your machine, then multiply by 2.3, 5.6 or 7.2 for a first guess of the others. Check it, because the ratios came from one CPU.
- **Do not choose l on a CPU by default.** It costs about 7 times n, and whether the extra accuracy pays for that is a question for your own data. I did not test accuracy here. The trade-offs are discussed in [choosing a YOLO model size](post:choosing-yolo-model-size) and [input resolution or model size](post:input-resolution-or-model-size).
- **Remember there are other levers.** More threads, smaller inputs and batching all change the numbers. The thread effect is in [how many CPU threads YOLO needs](post:yolo-cpu-threads-how-many), and the input-size effect is in [YOLO input size and CPU latency](post:yolo-input-size-cpu-latency-measured).
- **Look at start-up and memory too.** The larger models take longer to load and use more RAM, covered in [YOLO cold start and memory in ONNX Runtime](post:yolo-cold-start-and-memory-onnx-runtime).

## Limits of this test

- One laptop, one CPU family, 6 threads, ONNX Runtime only. PyTorch and OpenVINO give different numbers. See [ONNX vs OpenVINO](post:onnx-vs-openvino) and [PyTorch vs ONNX Runtime for YOLO11](post:pytorch-vs-onnx-runtime-yolo11-n-s-m).
- Random input and a forward pass only. Real frames add decoding, preprocessing and NMS.
- Other programs were running. The timing noise shows in the worst-repeat column and in the spread of the same model between experiments.
- No accuracy was measured. A faster model is not a better choice if it misses the objects you care about.
- Only one input size (640) and batch 1.

## Run it yourself

The script is [week_suite.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/week_suite.py) in the blog's repository, and the raw results for all of these experiments are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_2026-12-25). It needs `ultralytics`, `onnxruntime`, `opencv-python`, `numpy` and `torch`:

```
python week_suite.py workdir outdir model_sizes
```

It exports the four models and writes `model_sizes.json`. Run it with nothing else open if you want tighter numbers than mine.

## Summary

On a 6-core laptop CPU in ONNX Runtime at 640, YOLO11 n, s, m and l took about 68, 154, 376 and 489 ms per frame, a ratio of roughly 1 : 2.3 : 5.6 : 7.2, with ONNX files of 10, 36, 77 and 97 MB. Use the ratios to plan, time one model on your own hardware, and treat the single millisecond values as one laptop in one session.

## Related reading

- [OpenCV dnn vs ONNX Runtime for YOLO11](post:opencv-dnn-vs-onnx-runtime-yolo)
