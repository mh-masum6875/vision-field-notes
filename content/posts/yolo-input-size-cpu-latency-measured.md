---
title: "YOLO Input Size and CPU Latency: 320 to 1280, Measured"
description: "YOLO11s in ONNX Runtime on a laptop CPU at seven input sizes from 320 to 1280: latency, the ratio to 640, and how it compares with simple pixel counting."
category: "Edge Hardware and Deployment"
date: 2026-12-28
tags: [yolo, cpu, benchmark, input-size, onnx-runtime, latency, resolution]
---

The usual rule of thumb is that YOLO cost follows the number of pixels. Double the width and height and you do about four times the work. I wanted to see how close that gets on a CPU, so I timed one model at seven input sizes and compared the measured curve with the pixel arithmetic. It is one laptop and one model, so treat it as a worked example.

## What I measured

- **Machine:** AMD Ryzen 5 4600H laptop, 6 cores and 12 threads, Windows 11, CPU only (the laptop's RTX 3050 was not used).
- **Software:** Ultralytics 8.4.214, ONNX Runtime 1.32.0, PyTorch 2.14.1 (CPU), OpenCV 5.0.0.
- **Model:** YOLO11s, stock weights, exported to ONNX once per input size (320, 416, 480, 640, 800, 960, 1280), batch 1.
- **Runtime settings:** ONNX Runtime with 6 intra-op threads and 1 inter-op thread, CPU provider.
- **Method:** random input, forward pass only (no image decoding, no NMS). For each size, 5 warm-up runs and then 20 timed runs, repeated 3 times. The table shows the best of the three medians. The worst median is in the chart as the top of each bar's whisker.
- **Caveat:** this is a laptop and other programs were running. The same YOLO11s forward pass at 640 measured about 122 ms in one experiment of mine and about 147 to 155 ms in others, hours apart. So absolute milliseconds moved. Trust the ratios and the shape more than any single number.

The script is `week_suite.py` in the repository, linked at the end.

## Results

![Bar chart of YOLO11s ONNX Runtime median latency by input size on a Ryzen 5 4600H: 42 ms at 320, 64 ms at 416, 81 ms at 480, 147 ms at 640, 230 ms at 800, 338 ms at 960 and 627 ms at 1280. Dots show the time that pixel counting predicts from the 640 result.](img:yolo-input-size-cpu-latency-measured.png "Best median of three repeats per size; whiskers reach the worst repeat. Dots: 640 time scaled by pixel count. One laptop, one model.")

| Input size | Median (ms) | Frames/s | Ratio to 640 | Pixel ratio to 640 |
|---|---|---|---|---|
| 320 | 42.5 | 23.5 | 0.29 | 0.25 |
| 416 | 63.7 | 15.7 | 0.43 | 0.42 |
| 480 | 80.5 | 12.4 | 0.55 | 0.56 |
| 640 | 146.7 | 6.8 | 1.00 | 1.00 |
| 800 | 230.3 | 4.3 | 1.57 | 1.56 |
| 960 | 338.5 | 3.0 | 2.31 | 2.25 |
| 1280 | 627.2 | 1.6 | 4.27 | 4.00 |

The pixel ratio is (size / 640) squared. Frames per second is 1000 divided by the median.

## What it shows

**For most of the range the measured curve follows pixel counting closely.** At 416, 480 and 800 the measured ratio is within about 0.015 of the pixel ratio. A 480 input took 0.55 of the 640 time, and pixel counting says 0.56. If you need a quick estimate for a size you have not tested, scale the time you measured at 640 by (size / 640) squared and you will usually be close.

**The curve departs from it at both ends.** At 320 the pixel arithmetic says 640 should be four times slower, which would be a ratio of 0.25 and about 37 ms. I measured 42.5 ms, a ratio of 0.29, so the small input was about 16% slower than the arithmetic. At 1280 the arithmetic says 4.0 times, and I measured 4.27 times, about 7% worse, and 627 ms in total.

**These departures are modest, and I did not test why.** A plausible explanation for 320 is fixed costs that do not shrink with the image, for example the cost of starting each operator, which would matter more when the actual work is small. For 1280 it could be larger intermediate tensors that no longer fit well in the CPU caches. Both are guesses. I did not run anything that separates them.

**The 320 and 640 points carry the most doubt.** At 320 the worst repeat was 66.7 ms against a best of 42.5 ms, and the 95th percentile was 111 ms, so that point was disturbed by something else running. The 640 point is the reference for every ratio in the table, so any noise in it shifts the whole column. If the true 640 time were nearer the 122 ms I saw in another experiment, the ratios for the larger sizes would look worse than pixel counting and the ratios for the smaller sizes would look better. That is one reason I would not read much into differences of a few percent.

**The 'candidates over 0.25' count is not accuracy.** The script also counted how many raw output boxes had a class score above 0.25 on the sample image `bus.jpg`, with a plain resize and no NMS. The counts were 53, 52, 49, 49, 44, 41 and 47 for 320 up to 1280. This is only a rough sanity check that the model was producing sensible output at each size. Raw candidate boxes include many duplicates of the same object, and the count does not say whether the boxes are correct or whether small objects were found. I did not measure accuracy or mAP, so I cannot tell you which size detects better. Do not read the count as a quality score.

## What to do with this

- **Estimate by area, then check.** Use the pixel ratio for a first guess, and time the size you actually plan to ship. Expect the extremes, very small and very large, to come out a bit slower than the arithmetic.
- **Lower resolution is a big lever for speed.** On this laptop, going from 640 to 480 saved about 66 ms per frame, and 640 to 320 saved about 104 ms. But resolution also changes what the model can see, and I did not measure that side. The trade-off between speed and detection quality is the subject of [choosing a YOLO model size](post:choosing-yolo-model-size).
- **Small objects are the usual reason not to go down.** If your targets are tiny in the frame, a lower input size can erase them. [Class imbalance and small objects](post:class-imbalance-and-small-objects) covers fixes such as tiling that avoid simply raising the resolution.
- **Combine with the other levers.** Thread count and runtime choice also change the numbers. See [how many threads YOLO needs](post:yolo-cpu-threads-how-many) and [CPU-only inference with OpenVINO and ONNX Runtime](post:cpu-only-inference-openvino-onnx-runtime). For overall frame rates on this laptop, see [how many FPS YOLO gets on a CPU](post:yolo-cpu-fps-measured-on-a-laptop).

## Limits of this test

It is one model (YOLO11s), one CPU, one runtime, batch 1, and a forward pass on random data. I did not time image decoding, resizing or NMS, which add to the per-frame cost in a real pipeline (resizing and decoding are covered in [the preprocessing cost post](post:yolo-preprocessing-cost-resize-and-decode)). Changing the model size instead of the input size is the other big lever, measured in [YOLO11 n, s, m and l on the same CPU](post:yolo11-n-s-m-l-cpu-latency-measured). I did not measure accuracy at any size. Each size was a separate ONNX export, run in sequence, so slow drift in what else the laptop was doing could have affected some sizes more than others. A different CPU, memory speed or runtime could shift the departures from pixel counting up or down, even if the broad rule holds.

## Run it yourself

The script is [`week_suite.py`](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/week_suite.py) and the raw results for this post are in [the results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_2026-12-25), file `input_sizes.json`. It needs `ultralytics`, `onnxruntime`, `opencv-python` and `numpy`. It exports YOLO11s at each size, times it, and saves the medians. Edit the size list and thread count to fit your machine, and close other programs first if you can.

## Summary

On a 6-core laptop CPU, YOLO11s in ONNX Runtime took 42.5 ms at 320, 146.7 ms at 640 and 627 ms at 1280. In the middle of that range, time followed the pixel count within a few percent. At 320 it was about 16% slower than pixel counting predicts and at 1280 about 7% slower. Use area as a first estimate, measure the size you will ship, and remember that this says nothing about accuracy.
