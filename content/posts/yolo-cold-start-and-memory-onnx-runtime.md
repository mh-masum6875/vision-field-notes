---
title: "YOLO Cold Start and Memory in ONNX Runtime: n, s, m and l"
description: "Session create time, first run versus second run and resident memory for YOLO11 n, s, m and l in fresh ONNX Runtime processes on a 6-core laptop CPU."
category: "Edge Hardware and Deployment"
date: 2027-01-02
tags: [yolo, cpu, benchmark, cold-start, memory, onnx-runtime, yolo11, deployment]
---

Most YOLO benchmarks time the steady state, with the model loaded and warmed up. That is the wrong number if your service restarts, scales to zero or starts on demand: the first answer waits for the model to load, and the memory a process takes decides how many copies fit on a machine. So I measured both for four YOLO11 sizes, each in a fresh process.

This is one laptop with other programs running, so read it as a worked example. The script is in the blog's repository.

## What I measured

- **Machine:** AMD Ryzen 5 4600H (6 cores, 12 threads), Windows 11, no GPU used.
- **Software:** Ultralytics 8.4.214 (used for the export), ONNX Runtime 1.32.0, PyTorch 2.14.1, psutil for memory.
- **Models:** YOLO11n, s, m and l exported to ONNX at 640 x 640, batch 1, as in the [model size post](post:yolo11-n-s-m-l-cpu-latency-measured).
- **Method:** for each model I started a new Python process, three times. The process imported `onnxruntime`, `numpy` and `psutil`, read its memory use, created an `InferenceSession` (6 intra-op threads, 1 inter-op thread, CPU provider) and timed that. Then it ran one random 640 x 640 input twice and timed each run. It then ran 5 more times and read the resident memory (the `rss` value from psutil) at the end.
- **What is not included:** starting Python itself and importing the libraries. Only session creation and the first two runs are timed. Real start-up is longer.
- **Caveat:** every first-run and second-run number is a single run, not a median, so it is noisy.

Absolute times on this laptop moved between experiments. Other programs were running, and the same YOLO11s ONNX forward pass at 640 measured about 122 ms in one experiment and about 147 to 155 ms in others. Trust ratios and shapes more than single numbers.

## Results

![Two panels. Left: bars of mean session creation, first run and second run times for YOLO11 n, s, m and l with the three repeats as dots; session creation averages 158, 228, 474 and 667 ms. Right: resident memory after warm-up of 156, 257, 438 and 427 MB for n, s, m and l, against 60 MB before loading.](img:yolo-cold-start-and-memory-onnx-runtime.png "Three fresh-process repeats per model; bars are the mean, dots the individual repeats. One laptop.")

Values are the mean of three repeats, with the range of the three in brackets.

| Model | Create session (ms) | First run (ms) | Second run (ms) | Memory after (MB) | Increase over 60 MB |
|---|---|---|---|---|---|
| YOLO11n | 158 (155 to 164) | 94 (82 to 114) | 99 (77 to 118) | 156 | 96 |
| YOLO11s | 228 (177 to 302) | 171 (155 to 197) | 207 (168 to 228) | 257 | 197 |
| YOLO11m | 474 (415 to 537) | 523 (460 to 581) | 487 (436 to 580) | 438 | 378 |
| YOLO11l | 667 (463 to 839) | 586 (553 to 613) | 613 (542 to 652) | 427 | 367 |

Before any model was loaded, every process sat at 60 MB. The memory after warm-up was within 1 MB across the three repeats of each model (156 or 157 for n, 257 or 258 for s, 438 for m, 427 or 428 for l), so the memory numbers are very stable. The times are not.

## What it shows

**Loading is a real cost, and it grows with the model.** Creating the session took about 0.16 s for n, 0.23 s for s, 0.47 s for m and 0.67 s for l on average. Add the first run and the time until the first answer is about 0.25 s for n, 0.40 s for s, 1.0 s for m and 1.25 s for l (mean create time plus mean first run). For l the three session-create times were 463, 699 and 839 ms, so load time was not repeatable.

**The first run was not clearly slower than the second.** I expected the first run to be the expensive one. In this data it was not. For n, s and l the first-run mean was lower than the second-run mean, and for m it was higher, and the repeats overlap in every case. With one run per repeat I cannot say there is a first-run penalty here. It could be smaller than the noise, or hidden in session creation. I did not test which.

**Memory grew roughly with the file size, but not exactly.** The ONNX files are 10, 36, 77 and 97 MB. The memory increase after loading was 96, 197, 378 and 367 MB, which is about 9 times the file for n, 5 times for s, 5 times for m and 4 times for l. So the process takes several times the file size, but the multiple is not constant. I did not look at what the extra memory is made of, so I will not guess.

**Memory for l was not higher than for m.** The l model has more parameters and a bigger file than m, yet its memory after warm-up was 427 MB against 438 MB for m, and this held in all three repeats (427 or 428 against 438). This is unexplained. I did not investigate it, so I do not have a reason to offer. The result is repeatable on this machine, but I would not assume l always uses less memory than m elsewhere. Check on your own setup.

## What to do with this

- **Services that restart.** A model that takes 1 second to become ready is fine when it restarts once a month and painful when it restarts in a crash loop. If you have a watchdog that restarts a stuck process (see [watchdogs for unattended edge boxes](post:watchdogs-for-unattended-edge-boxes)), count the load time as downtime. On this laptop that is about a quarter of a second for n and over a second for l, plus the Python start-up I did not time.
- **Scale to zero.** If an instance is started when the first request arrives, the first caller waits for the load. For n or s that is a fraction of a second here. For m or l it is about a second or more, and the real wait is longer because Python start-up, imports and any container start are on top. Keep a warm instance, or load the model before the instance accepts traffic. The container side is in [dockerizing a computer vision app](post:dockerize-a-computer-vision-app).
- **Do a warm-up run anyway.** The first run was not clearly slower here, but a dummy frame before you accept traffic is cheap insurance.
- **Budget memory per process, not per file.** Plan for about 160 to 440 MB per process for these four models, which already includes the 60 MB the bare process used, before your decoder, tracker and frame buffers. Two copies of m would take about 880 MB. [Memory budgets on small boards](post:memory-budgets-on-small-boards) goes through how to add this up, and [scaling to hundreds of camera streams](post:scaling-to-hundreds-of-camera-streams) covers sharing one model across streams instead of loading one per stream.
- **Time your own start-up** in a fresh process, three times or more, and look at the range. See [measuring FPS and latency correctly](post:measuring-fps-and-latency-correctly).

## Limits of this test

- Three repeats per model, and a single run for the first and second inference, so the time columns are noisy. The ranges are shown for that reason.
- Only session creation and the first two runs were timed. Python start-up and imports were not.
- The model file may have been in the operating system's file cache after the first repeat. I did not clear it (I did not check either), so a first start after a reboot, or from a slow disk or network drive, would take longer.
- Memory is the resident set size reported by psutil on Windows at one moment, after 7 runs. Peak memory during loading was not measured.
- One laptop, one runtime (ONNX Runtime 1.32.0, CPU provider, 6 threads), random input, 640 x 640 and batch 1. PyTorch and OpenVINO would behave differently, see [ONNX vs OpenVINO](post:onnx-vs-openvino) and [CPU-only inference with OpenVINO and ONNX Runtime](post:cpu-only-inference-openvino-onnx-runtime).

## Run it yourself

The script is [week_suite2.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/week_suite2.py) in the blog's repository, and the raw results are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_2026-12-25). It needs `ultralytics`, `onnxruntime`, `psutil`, `numpy` and `torch`, and it expects the ONNX exports that `week_suite.py` creates, so run that first:

```
python week_suite2.py workdir outdir
```

The cold-start part writes `cold_start.json`. The same script also runs the PyTorch comparison, covered in [PyTorch vs ONNX Runtime for YOLO11](post:pytorch-vs-onnx-runtime-yolo11-n-s-m).

## Summary

In fresh ONNX Runtime processes on a 6-core laptop CPU, creating a session took about 0.16 s for YOLO11n, 0.23 s for s, 0.47 s for m and 0.67 s for l, and memory after warm-up was 156, 257, 438 and 427 MB against 60 MB before loading. The first run was not clearly slower than the second, and memory for l was not higher than for m, which I cannot explain. For services that restart or scale to zero, plan for load time plus Python start-up, warm the model before taking traffic, and budget memory for each process separately.

## Related reading

- [Why the First YOLO Inference Takes Seconds](post:yolo-first-inference-is-slow-warmup)
- [OpenCV dnn vs ONNX Runtime for YOLO11](post:opencv-dnn-vs-onnx-runtime-yolo)
- [Importing torch Costs More Memory Than the Model](post:python-import-memory-torch-opencv-onnxruntime)
