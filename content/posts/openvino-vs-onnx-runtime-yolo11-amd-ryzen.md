---
title: "OpenVINO vs ONNX Runtime for YOLO11 on an AMD Ryzen CPU: Measured"
description: "OpenVINO and ONNX Runtime timed on the same YOLO11 files on a Ryzen 5 4600H: OpenVINO won on the nano model, ONNX Runtime on small and medium."
category: "Edge Hardware and Deployment"
date: 2027-01-04
tags: [yolo, cpu, benchmark, openvino, onnx-runtime, latency]
---

OpenVINO is an Intel project, so the obvious question for anyone with an AMD laptop is whether it is worth installing at all. I ran both OpenVINO and ONNX Runtime on the same exported YOLO11 files on a Ryzen 5 4600H and timed them. The answer was mixed, and I think the mixed answer is more useful than a clean winner. Everything below is one AMD laptop. It says nothing about Intel CPUs, which is the hardware OpenVINO is built for.

## What I measured

- **Machine:** AMD Ryzen 5 4600H, 6 cores and 12 threads, Windows 11, CPU only (the laptop's RTX 3050 was not used).
- **Software:** OpenVINO 2026.5.1 and ONNX Runtime 1.32.0 in the same Python environment. YOLO11 exported with Ultralytics 8.4.214 to ONNX, opset 17, no simplify. Both runtimes loaded the **same `.onnx` file**.
- **Settings:** 6 threads for both (`intra_op_num_threads` in ONNX Runtime, `INFERENCE_NUM_THREADS` in OpenVINO), OpenVINO with the `LATENCY` performance hint, batch 1, random input, forward pass only.
- **Method:** 5 warm-up runs, then 20 timed runs, repeated 3 times. I report the best of the three medians and the worst of the three, so you can see the spread.
- **Two experiments:** the three model sizes (n, s, m) at 640, and YOLO11s at 320, 480 and 640.
- **Caveat:** other programs were running on the laptop, so absolute times move between experiments hours apart. Trust the ratios and the shapes more than the milliseconds.

## Results

![Two bar charts of median latency, ONNX Runtime against OpenVINO on a Ryzen 5 4600H at 6 threads. By model at 640: YOLO11n 65 against 54 ms, YOLO11s 145 against 164 ms, YOLO11m 394 against 438 ms. For YOLO11s by input size: 320 pixels 38 against 33 ms, 480 pixels 80 against 91 ms, 640 pixels 148 against 153 ms. Black ticks show the worst repeat.](img:openvino-vs-onnx-runtime-yolo11-amd-ryzen.png "Best of three medians per bar, black tick at the worst of the three. Lower is better. One laptop.")

By model, at 640 x 640:

| Model | ONNX Runtime (ms) | OpenVINO (ms) | OpenVINO vs ONNX Runtime | OpenVINO compile time |
|---|---|---|---|---|
| YOLO11n | 64.9 (worst 69.5) | 53.7 (worst 61.9) | 17% faster | 1103 ms |
| YOLO11s | 145.2 (worst 146.2) | 163.7 (worst 187.2) | 13% slower | 832 ms |
| YOLO11m | 393.8 (worst 429.6) | 437.8 (worst 451.0) | 11% slower | 1211 ms |

YOLO11s by input size:

| Input | ONNX Runtime (ms) | OpenVINO (ms) | OpenVINO vs ONNX Runtime |
|---|---|---|---|
| 320 | 38.3 (worst 40.2) | 32.9 (worst 53.4) | 14% faster, but see below |
| 480 | 80.5 (worst 85.6) | 91.4 (worst 94.9) | 14% slower |
| 640 | 148.1 (worst 150.3) | 152.8 (worst 158.3) | 3% slower |

The percentages compare the best medians. "Compile time" is how long `compile_model` took in OpenVINO. I did not time ONNX Runtime's session creation, so I cannot compare that.

## What it shows

**OpenVINO was faster for the smallest model and slower for the other two.** For YOLO11n it took 53.7 ms against 64.9 ms, and the two ranges did not overlap (OpenVINO's worst repeat, 61.9 ms, was still below ONNX Runtime's best). For YOLO11s and YOLO11m, ONNX Runtime was ahead by roughly 11 to 13 percent.

**The input-size result is not a clean win either way.** At 320, OpenVINO's best median (32.9 ms) beat ONNX Runtime's (38.3 ms), but its worst repeat was 53.4 ms, worse than anything ONNX Runtime did. At 480, ONNX Runtime was ahead by about 11 ms. At 640 the two were within 3 percent, which I would call a tie given the noise.

**The same setting gave different gaps in two experiments.** YOLO11s at 640 appears in both tables. In the model experiment OpenVINO was 13 percent slower (163.7 against 145.2 ms). In the size experiment it was 3 percent slower (152.8 against 148.1 ms). Nothing was changed between them except the time they ran. ONNX Runtime barely moved (145.2 and 148.1 ms) while OpenVINO moved by 11 ms, and its worst repeat in the first experiment reached 187.2 ms. OpenVINO was also the less steady one in [my earlier OpenVINO comparison](post:onnx-vs-openvino), where it was fastest but its median moved between runs.

**Compile time is small but real.** OpenVINO needed 0.8 to 1.2 seconds to compile each model once. That does not matter for a service that starts once and runs for days, and it does matter for a script you launch for every image.

**Earlier numbers do not match these.** In that earlier post OpenVINO's latency-hint time for YOLO11s was 71 to 87 ms, well below ONNX Runtime. Here it is 153 to 164 ms and slower. Those were different sessions with other work running at different moments, and I did not find out why they differ so much. If you take one thing from this, take that: on this laptop the OpenVINO result moved a lot between sessions, and the ONNX Runtime result moved much less.

## What to do with it

- **Do not pick on this table.** A 3 percent gap, or a gap that changes from 13 to 3 percent between two runs, does not decide anything. Time both on your own machine with your own model and input size.
- **If you have a nano model at 640, OpenVINO is worth a test on a Ryzen too.** That was the one case with a clear gap.
- **If you run small or medium models and want the steadier path,** ONNX Runtime was at least as fast here and varied less between repeats. [Graph optimization options](post:onnx-runtime-graph-optimization-options-measured) are worth a look before you give up on it.
- **Settings matter as much as the runtime.** Thread count and the OpenVINO hint change the result a lot. Those two are tested in [How Many Threads Does OpenVINO Need](post:openvino-thread-count-yolo11s) and [Latency vs Throughput Hint](post:openvino-performance-hints-latency-vs-throughput).
- **Plan for the model you will really run.** The single-model sweeps are in [YOLO11 n, s, m, l latency](post:yolo11-n-s-m-l-cpu-latency-measured) and [input size and latency](post:yolo-input-size-cpu-latency-measured). PyTorch against ONNX Runtime is in [this comparison](post:pytorch-vs-onnx-runtime-yolo11-n-s-m).

## Limits of this test

- It is one AMD laptop. OpenVINO is developed by Intel for Intel CPUs, and an Intel machine may show a different picture. I did not test one.
- Each point is three medians of 20 runs. That is enough to see large differences and not enough to settle small ones. Use the worst-repeat figure as a guide to how far to trust a gap.
- Random input and forward pass only: no pre-processing, no NMS, no decoding. Accuracy was not measured, and I did not compare the outputs of the two runtimes in this test.
- Other programs were running on the laptop, as noted above.
- Only the `LATENCY` hint with 6 threads for OpenVINO. Other settings, including the `THROUGHPUT` hint, are in the sibling posts.

For the wider background on the two runtimes see [CPU-Only Inference: OpenVINO and ONNX Runtime](post:cpu-only-inference-openvino-onnx-runtime), and [what changed in OpenVINO 2026.5](post:openvino-2026-5-what-changed-before-you-upgrade) if you are deciding whether to upgrade. For thread choice in ONNX Runtime see [how many CPU threads YOLO needs](post:yolo-cpu-threads-how-many). If your pipeline also decodes video, [decode speed for H.264 and H.265](post:opencv-video-decode-speed-h264-h265) is part of the total.

## Run it yourself

The script is [week_suite3_openvino.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/week_suite3_openvino.py) and the raw numbers are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_2027-01-04) (`ov_vs_ort_models.json` and `ov_vs_ort_sizes.json`). You need `openvino`, `onnxruntime` and `numpy`, and the exported ONNX files in one folder:

```
python week_suite3_openvino.py modeldir outdir
```

Close other programs first, since it times CPU work.

## Summary

On a Ryzen 5 4600H with 6 threads, OpenVINO was 17 percent faster than ONNX Runtime on YOLO11n at 640, 11 to 13 percent slower on YOLO11s and YOLO11m, and close to a tie on YOLO11s at 640. The OpenVINO numbers moved more between experiments than the ONNX Runtime ones. This is one AMD laptop, so say nothing about Intel from it. Time both on your own hardware before you decide.

## Related reading

- [Importing torch Costs More Memory Than the Model](post:python-import-memory-torch-opencv-onnxruntime)
