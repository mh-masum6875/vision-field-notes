---
title: "How Many FPS Does YOLO Get on a CPU? Measured on a Laptop"
description: "YOLO11s timed on a Ryzen 5 4600H with no GPU: 6 FPS at 640, 10 at 480, 18 at 320, plus where the time per frame goes and how to repeat the test."
category: "Edge Hardware and Deployment"
date: 2026-12-23
tags: [yolo, cpu, fps, latency, benchmark, pytorch, edge-ai]
---

People ask "how many FPS does YOLO run at on a CPU?" and get answers like "30 FPS" or "5 FPS" with no machine, model or image size attached. Those numbers are useless on their own. So I timed one model on one laptop and kept the script, so you can repeat it on your own hardware.

This is one model on one machine. Read it as a worked example, not a ranking.

## What I measured

- **Machine:** a laptop with an AMD Ryzen 5 4600H (6 cores), Windows 11, no GPU used.
- **Software:** Ultralytics 8.4.214 and PyTorch 2.14.1 running on the CPU, with the default 6 threads.
- **Model:** YOLO11s, the stock pretrained weights.
- **Input:** the `bus.jpg` picture that ships with Ultralytics (1080 x 810), read from disk for every frame, so JPEG decoding is included.
- **Method:** 10 warm-up frames, then 100 timed frames per input size, one frame at a time. The numbers below are medians.

## Results

![Stacked bar chart of the median time per frame for YOLO11s on a Ryzen 5 4600H: 55 ms at 320 pixels, 97 ms at 480 and 167 ms at 640, split into preprocess, inference, postprocess and image decode with the Python loop.](img:yolo-cpu-fps-measured-on-a-laptop.png "One run of tools/bench/cpu_pipeline_breakdown.py on 23 December 2026. Other programs were running on the laptop, so treat the exact values as approximate.")

| Input size | Inference only | Whole loop (decode to boxes) | FPS for the whole loop |
|---|---|---|---|
| 320 x 320 | 46 ms | 55 ms | 18.1 |
| 480 x 480 | 87 ms | 97 ms | 10.3 |
| 640 x 640 | 152 ms | 167 ms | 6.0 |

Three things stand out.

**1. Plain PyTorch on this CPU is not real time at 640.** About 6 FPS is fine for a photo or a once-a-second check and too slow for a live camera at full rate. This agrees with the PyTorch figure of roughly 160 ms in [ONNX vs OpenVINO](post:onnx-vs-openvino), which used a forward pass only. Switching to ONNX Runtime or OpenVINO, as that post shows, is the first thing to try.

**2. Input size matters more than almost anything else.** Going from 640 to 320 cut the whole loop from 167 ms to 55 ms, about three times faster. That is roughly what the pixel count predicts, and it is the same arithmetic as in [CPU-Only Inference: OpenVINO and ONNX Runtime](post:cpu-only-inference-openvino-onnx-runtime). The price is accuracy on small objects, so check it on your own footage before you shrink the input. [Class Imbalance and Small Objects](post:class-imbalance-and-small-objects) explains why.

**3. Everything except inference is small here, but not zero.** Preprocessing and postprocessing together were 2 to 4 ms. Decoding the JPEG took about 5 ms on its own. The rest of the gap between "inference" and "whole loop" is Python and copying overhead. At 640 that is roughly 10 percent of the frame time; at 320 it is about 17 percent. If you only look at the model's own speed figure, you overestimate your frame rate. [Measuring FPS and Latency Correctly](post:measuring-fps-and-latency-correctly) covers this in detail.

## What this does not tell you

- It is a still image read again and again, not a video stream. Real streams add network and decoder cost; see [Hardware Video Decoding on Edge Devices](post:hardware-video-decoding-on-edge).
- It has only five detections in the frame. A crowded scene makes the postprocessing step longer.
- The 95th percentile times in my run were much worse than the median (for example about 350 ms at 640). I was using the laptop for other things while it ran, so tail latency here says more about my laptop than about YOLO. For a service that must never stall, measure on a quiet machine and look at the tail, as [Profiling a Python Vision Pipeline](post:profiling-a-python-vision-pipeline) explains.
- It is one model size. For how the YOLO11 sizes compare on accuracy and published speed, see [Choosing a YOLO Model Size](post:choosing-yolo-model-size).

## Repeat it on your machine

The script is [in the blog's repository](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/cpu_pipeline_breakdown.py). It needs `ultralytics` installed. Run it with your own weights and a path for the results:

```
python cpu_pipeline_breakdown.py yolo11s.pt results.json
```

It prints the median preprocess, inference and postprocess times, the whole-loop time and the FPS for 320, 480 and 640. Replace `bus.jpg` with a frame from your own camera if you want a fairer picture of your scene.

## Summary

On a six-core laptop CPU, YOLO11s in plain PyTorch ran at about 6 FPS at 640, 10 at 480 and 18 at 320, counting image decoding and box extraction. If you need more, shrink the input, move to ONNX Runtime or OpenVINO, or use a smaller model, and measure each change on your own hardware.
