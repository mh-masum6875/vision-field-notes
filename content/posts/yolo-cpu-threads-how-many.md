---
title: "How Many CPU Threads Does YOLO Need? A Measured Sweep"
description: "YOLO11s timed on a 6-core laptop CPU with 1 to 12 threads, in ONNX Runtime and PyTorch: where adding threads stops helping and when it starts to hurt."
category: "Edge Hardware and Deployment"
date: 2026-12-24
updated: 2026-12-25
tags: [yolo, cpu, threads, onnx-runtime, pytorch, benchmark, latency]
---

"How many threads should I give YOLO on a CPU?" has no universal answer, so I measured one. The result is a worked example on one laptop, not a rule for every machine. The script is in the blog's repository, so you can run it on your own hardware and get your own curve.

## What I measured

- **Machine:** AMD Ryzen 5 4600H, 6 physical cores and 12 logical processors, Windows 11, no GPU used.
- **Software:** Ultralytics 8.4.214, ONNX Runtime 1.32.0, PyTorch 2.14.1 (CPU).
- **Model and input:** YOLO11s, stock weights, exported to ONNX at 640 x 640, batch 1. Random input, forward pass only (no decoding or post-processing).
- **Method:** for each thread count, 5 warm-up runs and then 30 timed runs, repeated 3 times. The chart shows the best of the three medians as a line and the worst as the edge of the shaded band. In ONNX Runtime I set `intra_op_num_threads` to the thread count and `inter_op_num_threads` to 1. In PyTorch I used `torch.set_num_threads`.
- **Caveat:** I was using the laptop for other things while it ran. The gap between best and worst, shown as the shaded band, is a rough measure of that background noise.

## Results

![Line chart of median forward-pass latency for YOLO11s against thread count on a Ryzen 5 4600H. ONNX Runtime falls from 367 ms at one thread to 117 ms at six, 103 ms at eight and 99 ms at twelve. PyTorch falls from 518 ms at one thread to 197 ms at six and 174 ms at eight, then rises to 212 ms at twelve. A dotted line marks the six physical cores.](img:yolo-cpu-threads-how-many.png "Best median of three repeats per point; the band reaches up to the worst repeat. One laptop, one model.")

| Threads | ONNX Runtime (ms) | PyTorch (ms) |
|---|---|---|
| 1 | 367 | 518 |
| 2 | 189 | 312 |
| 3 | 168 | 265 |
| 4 | 138 | 249 |
| 6 | 117 | 197 |
| 8 | 103 | 174 |
| 12 | 99 | 212 |

## What it shows

**The first extra thread helps most.** Going from one thread to two nearly halved ONNX Runtime latency (367 to 189 ms). After that each added thread gives less. This is the usual pattern: part of the work cannot be split, and threads compete for memory bandwidth.

**Six threads got about 3.1 times the speed of one in ONNX Runtime, not 6 times.** 367 divided by 117 is 3.1. Even with every physical core busy, you do not get linear scaling.

**Past the physical core count, returns are small.** In ONNX Runtime, 8 threads (103 ms) beat 6 (117 ms) a little, and 12 threads (99 ms) was only slightly better again, with a wider spread between repeats. The extra threads here are the hyper-threads that share cores, and they add little for this kind of work.

**More threads can make PyTorch worse.** PyTorch was fastest at 8 threads (174 ms) and slower at 12 (212 ms). Using every logical processor was not the best choice there.

**ONNX Runtime was faster than PyTorch at every thread count in this test.** At 8 threads, 103 ms against 174 ms. That agrees with the single-setting comparison in [ONNX vs OpenVINO](post:onnx-vs-openvino), though both are one model on one CPU.

## What to do with this

- **One stream, lowest latency:** use about as many threads as physical cores, and test a couple above that. On this laptop 6 to 8 was the sweet spot.
- **Several streams on one machine:** do not give each stream all the cores. Two processes that each use 12 threads fight each other. Splitting the cores, for example 2 or 3 threads per stream, can give a better total than one fast stream and several starved ones. The [capacity thinking in this article](post:scaling-to-hundreds-of-camera-streams) is the place to start, and the per-stream cost comes from a test like this one.
- **Check what else runs.** Your own decoder, tracker and alert code also need CPU. Leave a core or two for them and measure the whole loop, as in [how many FPS YOLO gets on a CPU](post:yolo-cpu-fps-measured-on-a-laptop).
- **Read the spread, not only the best number.** Three repeats of the same run differed by up to 40 ms at 12 threads in ONNX Runtime. A single quick timing could have given a very different answer. See [Measuring FPS and Latency Correctly](post:measuring-fps-and-latency-correctly).

## Follow-ups

I kept measuring on the same laptop after this sweep. These posts build on it:

- [How Many Threads Does OpenVINO Need for YOLO11s?](post:openvino-thread-count-yolo11s) repeats the thread sweep with OpenVINO, so you can compare its curve with the ONNX Runtime one here.
- [OpenVINO vs ONNX Runtime for YOLO11 on an AMD Ryzen CPU](post:openvino-vs-onnx-runtime-yolo11-amd-ryzen) times both runtimes on the same files. OpenVINO won on the nano model and ONNX Runtime on the small and medium ones.
- [ONNX Runtime Graph Optimization Options, Measured](post:onnx-runtime-graph-optimization-options-measured) tests the optimization levels and the parallel execution mode. In that test the default level took about 140 ms per frame against 215 ms with optimization off.
- [YOLO Batch Size and CPU Throughput](post:yolo-batch-size-cpu-throughput) asks whether a bigger batch uses the cores better. On this CPU it did not: about 122 ms per image at batch 1 and 134 to 137 ms at batches of 8 and 16.

A note on comparing numbers across these posts. The later ONNX Runtime tests used 6 threads, which is the physical core count and the row in the table above where ONNX Runtime took 117 ms. They gave somewhat different times for the same model and size, around 147 to 155 ms for YOLO11s at 640. I was using the laptop for other work during every run, so the same setting measured differently on different days. That is why I keep repeating that the shape of a curve and the ratios between settings are worth more than any single millisecond value.

## Limits of this test

It is one model (YOLO11s), one input size (640), one CPU with simultaneous multithreading, and a forward pass on random data. A CPU with different core types, a server with many cores, or a different input size will give a different curve, and so will OpenVINO. The runtime choices are covered in [CPU-Only Inference: OpenVINO and ONNX Runtime](post:cpu-only-inference-openvino-onnx-runtime).

## Run it yourself

The script is [in the blog's repository](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/cpu_thread_sweep.py). It needs `ultralytics`, `onnxruntime` and `torch`:

```
python cpu_thread_sweep.py yolo11s.pt results.json
```

It exports the model to ONNX, times both runtimes at 1, 2, 3, 4, 6, 8 and 12 threads, and writes the medians to a JSON file. Change the `THREADS` list to match your core count.

## Summary

On a 6-core laptop CPU, YOLO11s in ONNX Runtime went from 367 ms with one thread to 117 ms with six and 99 ms with twelve, while PyTorch was best at eight threads and got worse at twelve. Match threads to physical cores, test a little above, and measure on your own machine before you decide.

## Related reading

- [RTX 3050 Laptop vs CPU for YOLO11: How Much Faster?](post:laptop-rtx-3050-vs-cpu-yolo11-speed)
