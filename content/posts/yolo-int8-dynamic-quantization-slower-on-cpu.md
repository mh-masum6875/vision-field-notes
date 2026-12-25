---
title: "I Quantized YOLO11s to INT8 and It Got 11 Times Slower on a CPU"
description: "ONNX Runtime dynamic INT8 quantization cut YOLO11s from 36.3 to 9.4 MB but took a laptop CPU from 134 ms to 1569 ms per frame. What I measured and why."
category: "Edge Hardware and Deployment"
date: 2026-12-29
tags: [yolo, cpu, benchmark, int8, quantization, onnx-runtime, latency]
---

"Quantize it to INT8 and it will run faster" is advice you see everywhere. I tried the most obvious version of it on my laptop: one call to ONNX Runtime's `quantize_dynamic` on a YOLO11s ONNX file. The file got almost four times smaller. The model got about 11.7 times slower.

The title is about this exact method on this exact CPU. It is not a claim that INT8 is slow in general. Properly done INT8 can be faster, and I did not test that here. What I can show is that the easiest route does not always work, and that you should time it before you ship it.

## What I measured

- **Machine:** AMD Ryzen 5 4600H laptop, 6 cores and 12 threads, Windows 11, CPU only (the laptop's RTX 3050 was not used). I used the laptop for other things while the tests ran, so absolute times move between experiments. The same YOLO11s ONNX forward pass at 640 measured about 122 ms in one experiment and about 147 to 155 ms in others. Trust ratios and shapes more than single numbers.
- **Software:** Ultralytics 8.4.214, ONNX Runtime 1.32.0, PyTorch 2.14.1 (CPU), OpenCV 5.0.0.
- **Model:** YOLO11s exported to ONNX at 640 x 640 (opset 17, no simplify), batch 1.
- **Quantization:** `quantize_dynamic(..., weight_type=QuantType.QInt8)`. Weights are stored as 8-bit integers. I did not change any other option.
- **Timing:** ONNX Runtime CPU provider, 6 intra-op threads, random input. 5 warm-up runs, then 15 timed runs, repeated 3 times. I report the best of the three medians, and the worst for the spread.
- **Extra checks:** the maximum and mean absolute difference between the two models' raw outputs on bus.jpg, and a count of raw candidate boxes with a score above 0.25 (before NMS, plain resize, no letterbox). That count is only a rough sanity check.

I did **not** measure accuracy or mAP. Nothing here says how good the INT8 model is at detecting objects.

## Results

![Two bar charts for YOLO11s in ONNX Runtime. Median latency is 134 ms for FP32 and 1569 ms for dynamic INT8, with worst repeats of 173 ms and 1639 ms. File size is 36.3 MB for FP32 and 9.4 MB for INT8.](img:yolo-int8-dynamic-quantization-slower-on-cpu.png "Best median of three repeats; the whisker reaches the worst repeat. One laptop, one model, one quantization method.")

| | FP32 | INT8 (dynamic) |
|---|---|---|
| Best median latency | 134.4 ms | 1569.1 ms |
| Worst median latency | 173.4 ms | 1639.0 ms |
| 95th percentile | 194.5 ms | 1681.9 ms |
| File size | 36.3 MB | 9.4 MB |
| Candidates above 0.25 on bus.jpg | 49 | 52 |

The ratios, computed from the table:

- **Latency:** 1569.05 divided by 134.42 is 11.7. Using the worst repeats, 1638.99 divided by 173.37 is 9.5. Either way it is roughly a ten-fold slowdown, far outside the noise between repeats.
- **Size:** 36.3 divided by 9.4 is 3.9, so the file is about 26 percent of the original size.

Output differences on bus.jpg: the mean absolute difference over the raw output tensor was 0.147 and the maximum was 177.1. The YOLO11 output tensor holds box coordinates in pixels as well as class scores, so a maximum of 177 may well sit in a coordinate value. I did not break it down by channel, so I cannot tell you how much it matters. The candidate count moved from 49 to 52, so the two models do not produce identical output. Whether the detections are still good enough is a question for a proper validation set, which I did not run.

## What it shows

**A smaller file did not mean a faster model.** Size and speed are separate. Storing weights in 8 bits saves disk and memory, but the time per frame depends on how the runtime executes the layers.

**Why it was slow: not verified.** I can tell you what the documentation says, and I can tell you what I did not test. The ONNX Runtime [quantization page](https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html) describes two approaches. Dynamic quantization "calculates the quantization parameters (scale and zero point) for activations dynamically", which means the scales are worked out at run time for each input. Static quantization first runs the model on a set of inputs called calibration data, so the activation scales are fixed before deployment. The page then says: "In general, it is recommended to use dynamic quantization for RNNs and transformer-based models, and static quantization for CNN models."

YOLO11 is a convolutional network, so I used the method the documentation does not recommend for this kind of model. A plausible reason it is slow is extra work done at run time, plus convolution kernels that are not well optimised for this path on this CPU. That is a likely explanation, not something I tested. I did not profile the quantized graph or look at which operators it contains. The same page also warns that some combinations are slow on x86-64 ("S8S8 with QOperator will be slow on x86-64 CPUs") and that "it is not rare to get worse performance on old devices". I did not check which of those applies to my file, and the page does not discuss Conv layers under dynamic quantization.

**The speed-up people expect comes from a different setup.** Static quantization with calibration data, in the QDQ format the same page describes, is what the documentation points at for CNNs. I have not run it, so I make no claim about how fast it would be on this laptop.

## What to do with this

- **Time every quantized model on the target device.** A one-line export can be slower, and you only find out by measuring. The method in [measuring FPS and latency correctly](post:measuring-fps-and-latency-correctly) applies: warm-up, many runs, repeats.
- **Do not judge by file size.** Smaller on disk is useful for storage and downloads, not a speed guarantee.
- **If you need INT8 on a CPU, start from the documentation's CNN advice.** Use static quantization with calibration images from your own cameras. The trade-offs, including calibration data and accuracy risks, are in [INT8 quantization for detectors](post:int8-quantization-explained).
- **Check accuracy separately.** Run a validation set through both models and compare, as you would for any change. My output-difference numbers are not a substitute.
- **Try cheaper wins first.** On this laptop the model size and thread count moved latency a lot, with no accuracy risk from a quantization method. See [how many CPU threads YOLO needs](post:yolo-cpu-threads-how-many), [YOLO11 n, s, m and l latency](post:yolo11-n-s-m-l-cpu-latency-measured) and [input size and latency](post:yolo-input-size-cpu-latency-measured). The baseline for what FP32 does on this machine is in [how many FPS YOLO gets on a CPU](post:yolo-cpu-fps-measured-on-a-laptop).

## Limits of this test

- One laptop CPU. A processor with different integer instructions (for example with VNNI) could behave very differently. The ONNX Runtime page itself discusses differences between CPU types.
- One model (YOLO11s), one input size (640), batch 1, random input for timing.
- One quantization recipe: dynamic, `QInt8` weights, default options otherwise. Not static quantization, not QDQ, not per-channel tuning, not quantization-aware training.
- No accuracy or mAP was measured. The "candidates above 0.25" count is a rough check on one image.
- Other programs were running, and the FP32 baseline here (134 ms) sits between the 122 ms and the 147 to 155 ms I saw in other experiments. The ten-fold gap is much bigger than that variation.

## Run it yourself

The script is [week_suite.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/week_suite.py) in the blog's repository (the `int8` experiment), and the raw numbers are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_2026-12-25) as `int8_dynamic.json`. The core of it is short:

```
from onnxruntime.quantization import quantize_dynamic, QuantType
quantize_dynamic("yolo11s.onnx", "yolo11s_int8.onnx", weight_type=QuantType.QInt8)
```

Then time both files with the same session settings. For the export step see [exporting YOLO to ONNX](post:export-yolo-to-onnx).

## Summary

Dynamic INT8 quantization of YOLO11s with ONNX Runtime shrank the file from 36.3 to 9.4 MB and made inference about 11.7 times slower on a Ryzen 5 4600H (134 ms to 1569 ms). The official documentation recommends static quantization for CNNs, and I used dynamic, which fits the result but is not a proven cause. The outputs also differ from the FP32 model, and I did not measure accuracy. Treat INT8 as something to time and validate on your own device, not as a free speed-up.

## Related reading

- [FP16, ONNX and INT8: What Happens to YOLO Accuracy](post:fp16-onnx-int8-accuracy-yolo11)
