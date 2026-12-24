---
title: "How Many Threads Does OpenVINO Need for YOLO11s? 1 to 12 Measured"
description: "OpenVINO on YOLO11s with 1 to 12 threads on a 6-core Ryzen: most of the gain came by 4 threads, and the curve is compared with ONNX Runtime."
category: "Edge Hardware and Deployment"
date: 2027-01-08
tags: [yolo, cpu, threads, benchmark, openvino, latency]
---

In an earlier post I measured how many CPU threads ONNX Runtime needs for YOLO11s ([How Many CPU Threads Does YOLO Need?](post:yolo-cpu-threads-how-many)). This is the same sweep for OpenVINO. OpenVINO is developed by Intel and this is an AMD CPU, so treat it as one worked example and not as a statement about Intel hardware.

## What I measured

- **Machine:** AMD Ryzen 5 4600H, 6 physical cores and 12 logical processors, Windows 11, CPU only (the laptop's RTX 3050 was not used).
- **Software:** OpenVINO 2026.5.1, YOLO11s exported to ONNX at 640 x 640 with Ultralytics 8.4.214 (opset 17), random input, forward pass only, batch 1.
- **Settings:** `PERFORMANCE_HINT=LATENCY` with `INFERENCE_NUM_THREADS` set to 1, 2, 3, 4, 6, 8 and 12, one synchronous request.
- **Method:** for each thread count, 5 warm-up runs and 15 timed runs, repeated 3 times. The line is the best of the three medians and the band reaches up to the worst.
- **Caveat:** other programs were running on the laptop, so the band is partly background noise.

## Results

![Line chart of median latency of YOLO11s against thread count on a Ryzen 5 4600H. OpenVINO falls from 414 ms at one thread to 230 at two, 177 at three, 145 at four, 139 at six, 129 at eight and 128 at twelve. A dashed ONNX Runtime line from an earlier session falls from 367 ms to 99 ms. A dotted line marks six physical cores.](img:openvino-thread-count-yolo11s.png "OpenVINO: best median of three repeats, band to the worst. ONNX Runtime: numbers from the earlier thread post, measured in a different session. One laptop.")

| Threads | OpenVINO best median (ms) | OpenVINO worst repeat (ms) | ONNX Runtime, earlier post (ms) |
|---|---|---|---|
| 1 | 413.9 | 428.8 | 367 |
| 2 | 230.3 | 248.9 | 189 |
| 3 | 176.8 | 181.7 | 168 |
| 4 | 145.4 | 154.9 | 138 |
| 6 | 139.1 | 164.0 | 117 |
| 8 | 128.8 | 153.5 | 103 |
| 12 | 127.8 | 140.4 | 99 |

The ONNX Runtime column is copied from the earlier post. **It was measured in a different session**, with other work running at a different time, so the comparison is indicative only. The drift is visible in a related test: ONNX Runtime with 6 threads gave 117 ms in the earlier post and 145 to 148 ms when I timed it again alongside OpenVINO ([OpenVINO vs ONNX Runtime](post:openvino-vs-onnx-runtime-yolo11-amd-ryzen)). That is a 24 to 27 percent change for the same runtime and setting. Compare shapes, not single numbers.

## What it shows

**Most of the gain came by 4 threads.** One to two threads cut the time from 413.9 to 230.3 ms (1.8 times faster). Four threads reached 145.4 ms, which is 2.85 times faster than one thread. That is already within 5 percent of the 6-thread median (139.1 ms).

**Going from 4 to 6 threads gave almost nothing.** The best medians differ by 6 ms, and the 6-thread worst repeat (164.0 ms) is above the 4-thread worst (154.9 ms). From this data I cannot say that 6 threads beat 4.

**Six threads gave about 3.0 times the speed of one**, not 6 times (413.9 divided by 139.1). The earlier ONNX Runtime sweep got a similar 3.1 times at 6 threads (367 divided by 117).

**Beyond 6, the curve is nearly flat and the spread is wide.** 8 threads gave 128.8 ms and 12 threads 127.8 ms, which is about 8 percent better than 6 threads. The spread between repeats at 6 and 8 threads was about 25 ms each, and the 95th percentile at 8 threads reached 207.5 ms. Using hyper-threads did not hurt the best median here, but it did not buy much either. Why the curve flattens I did not test. My guess, which I did not verify, is the same one as for ONNX Runtime: the extra threads are hyper-threads that share cores with the first six.

**Compared with ONNX Runtime, the shape is similar at the start and different at the end.** Both fell steeply up to about 4 threads. After that, ONNX Runtime kept improving (138 ms at 4, 99 ms at 12, a 28 percent drop), while OpenVINO went from 145.4 to 127.8 ms (12 percent). In this comparison, ONNX Runtime was faster at every thread count, by 5 percent at 3 and 4 threads and by 19 to 29 percent at 6, 8 and 12. Given the session drift above, I would only trust the direction.

## What to do with this

- **One stream, lowest time:** 4 to 6 threads is enough on this machine for OpenVINO. Testing 8 is cheap, but do not expect more than a few percent.
- **Several streams on one machine:** because the last threads add little, splitting the cores works well. Giving each stream 3 or 4 threads cost relatively little speed in the table (176.8 and 145.4 ms against 139.1 ms at 6). The capacity side is in [scaling to hundreds of camera streams](post:scaling-to-hundreds-of-camera-streams).
- **Many images at once:** thread count is only one of the settings. The hint changes how the CPU is shared between requests, and I tested that in [OpenVINO latency vs throughput hint](post:openvino-performance-hints-latency-vs-throughput).
- **Leave room for the rest.** Decoding, tracking and drawing need CPU as well, so measure the whole loop. [How many FPS YOLO gets on a CPU](post:yolo-cpu-fps-measured-on-a-laptop) shows how much the surrounding code adds.
- **Read the spread, not only the best number.** At 6 threads the three medians were 139.1 ms at best and 164.0 ms at worst. See [Measuring FPS and Latency Correctly](post:measuring-fps-and-latency-correctly).

## Limits of this test

- One model (YOLO11s), one input size (640), one CPU with simultaneous multithreading, forward pass on random data. A different CPU, especially an Intel one, may give a different curve.
- Three medians of 15 runs each. This is enough for the big picture and not for small differences such as 4 against 6 threads.
- The ONNX Runtime numbers come from a different session, as explained above. I did not rerun that sweep next to this one.
- Only the latency hint was used. I did not record how many threads the default would pick, and I did not test other OpenVINO threading options. Accuracy was not measured.

## Run it yourself

The script is [week_suite3_openvino.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/week_suite3_openvino.py), the numbers are in `ov_threads.json` in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_2027-01-04). It needs `openvino`, `onnxruntime` and `numpy`:

```
python week_suite3_openvino.py modeldir outdir
```

Edit the thread list in `ov_threads()` to match your core count and run it with other programs closed.

## Summary

On a 6-core Ryzen, OpenVINO running YOLO11s went from 414 ms with one thread to 145 ms with four, 139 ms with six and 128 ms with twelve. Four threads gave most of the gain and the extra threads added little with wider spread. ONNX Runtime, measured in an earlier session, kept improving to 99 ms at 12 threads, so the two curves differ in their tail. Test your own thread counts before you commit.
