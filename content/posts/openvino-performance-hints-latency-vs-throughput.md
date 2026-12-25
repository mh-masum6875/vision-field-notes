---
title: "OpenVINO Latency vs Throughput Hint on YOLO11s: Which to Use?"
description: "OpenVINO's two performance hints timed on YOLO11s on a Ryzen CPU: the throughput hint made one image 25% slower and a stream of images about 1.5 times faster."
category: "Edge Hardware and Deployment"
date: 2027-01-06
tags: [yolo, cpu, benchmark, openvino, throughput, latency]
---

OpenVINO has a setting called the performance hint. You pick `LATENCY` or `THROUGHPUT` when you compile the model, and it changes how the CPU is used. The names suggest an obvious choice, but the right one depends on how your program sends images in. I timed both on YOLO11s to see how big the difference is on a laptop CPU. This is one AMD machine, so the numbers say nothing about Intel CPUs, which OpenVINO is built for.

## What the hints are meant to do

From the [OpenVINO documentation on high-level performance hints](https://docs.openvino.ai/2026/openvino-workflow/running-inference/optimize-inference/high-level-performance-hints.html): `LATENCY` is the default and is meant for synchronous inference, one request at a time. `THROUGHPUT` is meant for asynchronous inference with several requests running in parallel. It selects the number of CPU or GPU streams, and the page warns that models may load more slowly and use more memory with it. It also says the application should ask OpenVINO for the optimal number of infer requests and keep that many running.

The [CPU device page](https://docs.openvino.ai/2026/openvino-workflow/running-inference/inference-devices-and-modes/cpu-device.html) adds that with several streams each stream has its own host thread and is pinned to its own group of physical cores. My reading of that is that one image goes through one stream and gets fewer cores than it would with a single stream. That is a guess I did not test directly; the timing below is consistent with it but does not prove it.

## What I measured

- **Machine:** AMD Ryzen 5 4600H, 6 cores and 12 threads, Windows 11, CPU only (the laptop's RTX 3050 was not used).
- **Software:** OpenVINO 2026.5.1, YOLO11s exported to ONNX at 640 x 640 with Ultralytics 8.4.214 (opset 17), random input, forward pass only.
- **Latency hint:** compiled with `PERFORMANCE_HINT=LATENCY` and `INFERENCE_NUM_THREADS=6`. OpenVINO reported 1 stream.
- **Throughput hint:** compiled with `PERFORMANCE_HINT=THROUGHPUT` and **no thread setting**, so OpenVINO chose its own. It reported 4 streams and 4 as the optimal number of infer requests. Compiling took 560 ms.
- **One image at a time:** 5 warm-up runs and 15 timed runs, repeated 3 times, one synchronous request.
- **A stream of images:** 60 images sent through an `AsyncInferQueue`, repeated 3 times, after a warm-up. The throughput model used a queue of 4 requests (the optimal number it reported). For comparison, the latency model was driven by a queue of 1.
- **Caveat:** other programs were running on the laptop, and the two compiled models do not use the same thread setting (6 against OpenVINO's default). So this compares the two ways of using OpenVINO, not the hint in isolation.

## Results

![Two charts for YOLO11s on a Ryzen 5 4600H. Left: median latency of one image, 131 ms with the latency hint and 164 ms with the throughput hint. Right: images per second for a stream of 60 images, 7.5 to 8.2 with the latency hint and one request in flight, 11.6 to 12.2 with the throughput hint and four in flight.](img:openvino-performance-hints-latency-vs-throughput.png "Left: best of three medians with a tick at the worst. Right: mean bar and the three repeats as dots. One laptop.")

| | Latency hint | Throughput hint |
|---|---|---|
| Streams | 1 | 4 |
| Optimal requests reported | not recorded | 4 |
| One image: best median | 130.7 ms | 163.8 ms |
| One image: worst median | 138.8 ms | 172.2 ms |
| One image: 95th percentile | 147.4 ms | 184.4 ms |
| Stream of 60 images, three repeats | 7.5, 7.7, 8.2 images/s (queue of 1) | 12.2, 11.6, 11.7 images/s (queue of 4) |

## What it shows

**For a single image, the throughput hint was slower.** 163.8 ms against 130.7 ms is about 25 percent more time. The ranges do not overlap: the throughput hint's best repeat (163.8) was worse than the latency hint's worst (138.8). If your program reads a frame, detects, and only then reads the next one, this is the cost.

**For a queue of images, the throughput hint was about 1.5 times faster.** The throughput hint gave 11.6 to 12.2 images per second, the latency hint with one request at a time gave 7.5 to 8.2. Comparing the worst of one with the best of the other, the gain is at least 1.4 times, and at most 1.6. The slowest throughput-hint repeat (11.6) was still well above the fastest latency-hint repeat (8.2).

**The queue-of-one number matches the single-image number.** 7.8 images per second on average is about 128 ms per image, close to the 131 ms synchronous median. That is a useful check that the queue added little overhead.

**Each image waits longer in the throughput setup.** With 4 requests in flight and about 11.8 images per second, each image spends roughly 4 divided by 11.8, about 340 ms, between being submitted and finishing. That is my calculation from the throughput figure, not a measured latency, and it assumes the queue stays full. It is still the point of the trade: more images per second, each one later.

## What to do with this

- **One camera, results needed now:** use `LATENCY` and a synchronous call. A live view or a trigger that reacts to each frame is this case.
- **Many images, only the total rate matters:** use `THROUGHPUT`, send requests asynchronously, and keep the number of requests OpenVINO reports in flight. Examples are offline video processing or batch jobs. A queue of one under the throughput hint would give you the slow single-image time without the gain, as the left side of the chart shows.
- **Several camera streams in one process:** this is where the throughput hint can pay off, but the extra delay per frame is real, so check your alert deadline. For capacity planning see [scaling to hundreds of camera streams](post:scaling-to-hundreds-of-camera-streams), and for the sharing question on other hardware see [sharing one accelerator across streams](post:sharing-one-accelerator-across-streams).
- **Do not assume batching is the answer.** In ONNX Runtime on this machine, batch size did not improve time per image ([batching on a CPU](post:yolo-batch-size-cpu-throughput)). Overlapping requests, as the throughput hint does, is a different method, and here it did help.
- **Measure the whole pipeline.** The rate above is the model alone. Decode and drawing take time too, as in [how many FPS YOLO gets on a CPU](post:yolo-cpu-fps-measured-on-a-laptop).

## Limits of this test

- One AMD laptop, one model, one input size. I did not test Intel CPUs.
- The two models differ in thread setting, as noted above, and I did not record which thread count OpenVINO chose for the throughput model.
- Three repeats each. The ranges are narrow here, but narrow ranges from three repeats are still a small sample.
- Nothing about accuracy was measured, and I did not test other queue lengths, so I cannot say whether 4 is the best for this machine, only that it is what OpenVINO reported.
- I did not compare with ONNX Runtime in this test. For that, see [OpenVINO vs ONNX Runtime for YOLO11](post:openvino-vs-onnx-runtime-yolo11-amd-ryzen), and for thread counts [How Many Threads Does OpenVINO Need](post:openvino-thread-count-yolo11s).

## Run it yourself

The script is [week_suite3_openvino.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/week_suite3_openvino.py), and the numbers are in `ov_hints.json` in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_2027-01-04). It needs `openvino`, `onnxruntime` and `numpy`:

```
python week_suite3_openvino.py modeldir outdir
```

Close other programs first. To add the missing control, set the same `INFERENCE_NUM_THREADS` on both compiled models.

## Summary

On a Ryzen 5 4600H, OpenVINO's throughput hint made one YOLO11s image about 25 percent slower (164 ms against 131 ms) and a stream of 60 images about 1.5 times faster (11.6 to 12.2 against 7.5 to 8.2 images per second). Use the latency hint when each frame matters on its own and the throughput hint when you can keep several requests in flight and only the total rate counts.

## Related reading

- [A Laptop GPU Is 20% Slower After One Minute of YOLO](post:laptop-gpu-thermal-throttling-yolo)
