---
title: "PyTorch vs ONNX Runtime for YOLO11n, s and m on a CPU"
description: "YOLO11n, s and m forward passes in PyTorch and ONNX Runtime on a 6-core laptop CPU: ONNX Runtime was 1.8 to 2.8 times faster, with a wide PyTorch spread."
category: "Edge Hardware and Deployment"
date: 2027-01-03
tags: [yolo, cpu, benchmark, pytorch, onnx-runtime, yolo11, latency]
---

If you run YOLO on a CPU, you can keep the `.pt` file and call it through PyTorch, or export it to ONNX and run it in ONNX Runtime. Both work. The question is how much time the export buys you. I timed the same three models both ways on one laptop and worked out the ratios.

This is one laptop with other programs running, so read it as a worked example. The script is in the blog's repository.

## What I measured

- **Machine:** AMD Ryzen 5 4600H (6 cores, 12 threads), Windows 11, no GPU used.
- **Software:** Ultralytics 8.4.214, ONNX Runtime 1.32.0, PyTorch 2.14.1. The PyTorch build reported in the results is `2.14.1+cu126`, and I ran it on CPU tensors only.
- **Models:** stock YOLO11n, s and m. PyTorch ran the `.pt` weights, loaded through Ultralytics and used as a plain model in eval mode, float32, on the CPU, inside `torch.inference_mode()`. ONNX Runtime ran the ONNX export at 640 x 640, batch 1 (see [how to export YOLO to ONNX](post:export-yolo-to-onnx)).
- **Threads:** 6 in both. I used `torch.set_num_threads(6)` for PyTorch and 6 intra-op threads and 1 inter-op thread in ONNX Runtime.
- **Method:** the same random 640 x 640 input for both, forward pass only, so no decoding, resize or NMS. For each model and runtime: 5 warm-up runs, then 15 timed runs, repeated 3 times. I kept the median of the best repeat and the median of the worst repeat.

Absolute times on this laptop moved between experiments. Other programs were running, and the same YOLO11s ONNX forward pass at 640 measured about 122 ms in one experiment and about 147 to 155 ms in others. So trust ratios and shapes more than single numbers.

## Results

![Grouped bars of median forward-pass latency at 640 with 6 threads. YOLO11n: PyTorch 171 ms, ONNX Runtime 81 ms. YOLO11s: PyTorch 429 ms, ONNX Runtime 156 ms. YOLO11m: PyTorch 654 ms, ONNX Runtime 369 ms. Whiskers reach the worst repeat, which is 235, 563 and 732 ms for PyTorch and 91, 180 and 388 ms for ONNX Runtime.](img:pytorch-vs-onnx-runtime-yolo11-n-s-m.png "Bars show the best of three repeat medians; whiskers reach the worst repeat. One laptop, forward pass only.")

| Model | PyTorch best (ms) | PyTorch worst (ms) | ONNX Runtime best (ms) | ONNX Runtime worst (ms) | Speed ratio, best | Speed ratio, worst |
|---|---|---|---|---|---|---|
| YOLO11n | 171.4 | 234.9 | 81.4 | 90.5 | 2.1 | 2.6 |
| YOLO11s | 428.8 | 563.4 | 155.5 | 179.6 | 2.8 | 3.1 |
| YOLO11m | 653.8 | 732.1 | 369.0 | 387.8 | 1.8 | 1.9 |

The speed ratio is PyTorch time divided by ONNX Runtime time, so 2.1 means ONNX Runtime took about half the time. I computed the "best" column from the best repeat of each runtime and the "worst" column from the worst repeat of each.

## What it shows

**ONNX Runtime was faster for all three models.** The compute speed ratio was about 2.1 for n, 2.8 for s and 1.8 for m. In plain terms, the export took roughly half the time or better in every case here.

**The ratio is not constant.** It was largest for s and smallest for m. A possible reading is that framework overhead matters less as the model gets bigger, but with three sizes and noisy numbers that is a guess, not a finding. I did not test why the ratio changes with size.

**PyTorch varied more between repeats.** The worst repeat was 37% slower than the best for n (171 to 235 ms), 31% slower for s (429 to 563 ms) and 12% slower for m (654 to 732 ms). ONNX Runtime's worst repeat was 11%, 16% and 5% slower than its best. With other programs running I cannot say whether PyTorch is more sensitive to background load or whether that was luck. What I can say is that a single PyTorch timing on this laptop could easily have been off by a third.

**The PyTorch s number is odd compared to my earlier test.** In [the thread sweep](post:yolo-cpu-threads-how-many), YOLO11s in PyTorch at 6 threads took 197 ms, and ONNX Runtime took 117 ms. Here the same model, same thread count and same size took 429 ms in PyTorch and 156 ms in ONNX Runtime. Both runtimes got slower, PyTorch far more. The two tests used a different script, a different run (15 timed runs per repeat against 30), and ran hours apart with other programs open. I do not know which of those caused it. It is the clearest example I have of why you should compare runtimes inside one experiment and not across experiments, and why I trust the ratios above more than the milliseconds.

**Why ONNX Runtime is faster is not tested here.** Two likely explanations are that exporting and loading into ONNX Runtime lets it optimise the graph before running, and that the PyTorch path carries more per-call overhead. I did not check either with a profile, so treat them as untested guesses. The effect of ONNX Runtime's graph optimisation levels is the subject of a separate test, [ONNX Runtime graph optimisation options measured](post:onnx-runtime-graph-optimization-options-measured).

## What to do with this

- **If you are CPU-bound and care about speed, export.** The cost is one export step and a second file to manage. [Exporting YOLO to ONNX](post:export-yolo-to-onnx) covers it. On this laptop it was worth a factor of 1.8 to 2.8.
- **Keep PyTorch for development.** It is easier to debug, and for training and quick experiments the speed gap does not matter. Use ONNX Runtime where the latency budget is real.
- **Compare against OpenVINO if you are on Intel.** I did not test it here. An earlier comparison is in [ONNX vs OpenVINO](post:onnx-vs-openvino), and the options for CPU-only inference are in [CPU-only inference with OpenVINO and ONNX Runtime](post:cpu-only-inference-openvino-onnx-runtime).
- **Check the export on your own data.** I did not measure accuracy at all. A mismatch in preprocessing or output decoding after export is a different kind of problem, see [preprocessing mismatches that cost accuracy](post:preprocessing-mismatches-that-cost-accuracy).
- **Measure, then trust the repeat range.** Take at least three repeats and look at the worst one, not only the best. See [measuring FPS and latency correctly](post:measuring-fps-and-latency-correctly).
- **Check the whole loop.** The numbers here are for the model alone. The full per-frame cost, including everything around it, is in [how many FPS YOLO gets on a CPU](post:yolo-cpu-fps-measured-on-a-laptop), and the model sizes themselves are in [YOLO11 n, s, m and l measured](post:yolo11-n-s-m-l-cpu-latency-measured).

## Limits of this test

- One laptop, one CPU family, 6 threads, 640 x 640, batch 1. Three model sizes only (no l here).
- Random input, forward pass only. Real use adds decoding, preprocessing and NMS, which I did not time here, so the end-to-end gap will probably be smaller than these ratios.
- Fifteen timed runs per repeat and three repeats is a small sample. The PyTorch spread is wide enough that the ratio for any single model could move by tens of percent on another day.
- The PyTorch model was used as a plain module in eval mode, not through the full Ultralytics predict path, and I did not try other PyTorch options such as compiling or different thread settings. Another PyTorch setup might do better.
- No accuracy was measured.

## Run it yourself

The script is [week_suite2.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/week_suite2.py) in the blog's repository, and the raw results are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_2026-12-25). It needs `ultralytics`, `onnxruntime`, `psutil`, `numpy` and `torch`, and it expects the ONNX exports made by `week_suite.py`, so run that first:

```
python week_suite2.py workdir outdir
```

The PyTorch comparison writes `torch_vs_ort.json`. Close other programs first if you want tighter numbers than mine.

## Summary

On a 6-core laptop CPU at 640 with 6 threads, ONNX Runtime ran YOLO11n, s and m about 2.1, 2.8 and 1.8 times faster than PyTorch (81 against 171 ms, 156 against 429 ms, 369 against 654 ms). PyTorch's worst repeat was up to 37% slower than its best, against up to 16% for ONNX Runtime. The ratios are the part to trust, because the same model measured quite differently in another experiment on the same laptop.

## Related reading

- [Why the First YOLO Inference Takes Seconds](post:yolo-first-inference-is-slow-warmup)
