---
title: "Resize, Decode and Convert: YOLO Preprocessing Cost on a CPU"
description: "Measured on a laptop CPU: OpenCV resize by interpolation at 720p, 1080p and 4K, JPEG vs PNG decode, BGR to RGB and float conversion, against a ~125 ms YOLO pass."
category: "Edge Hardware and Deployment"
date: 2026-12-30
tags: [yolo, cpu, benchmark, preprocessing, opencv, resize, jpeg, latency]
---

When people profile a YOLO pipeline on a CPU, they look at the model and forget what happens before it. Decoding the frame, shrinking it and converting it to the right layout all take time. I measured these steps with OpenCV on a laptop and found one surprise: the interpolation option that OpenCV recommends for shrinking images was the slowest by a wide margin on large frames.

All of this is on one machine, so read the shapes more than the single numbers.

## What I measured

- **Machine:** AMD Ryzen 5 4600H laptop, 6 cores and 12 threads, Windows 11, CPU only (the laptop's RTX 3050 was not used). I used the laptop for other things while the tests ran, so absolute times move between experiments hours apart. The same YOLO11s ONNX forward pass at 640 measured about 122 ms in one experiment and about 147 to 155 ms in others. That is the yardstick I compare against below.
- **Software:** OpenCV 5.0.0 (`cv2`), Ultralytics 8.4.214, ONNX Runtime 1.32.0, PyTorch 2.14.1 CPU.
- **Test frames:** this is the important caveat. The frames are **bus.jpg upscaled to 1280x720, 1920x1080 and 3840x2160**, not real camera frames. The resize numbers depend on frame size, not on content, so I trust them more. The JPEG and PNG decode times depend on image content and noise, and an upscaled picture is unusually smooth. Treat decode times as indicative only. A real camera frame with sensor noise would likely be bigger and slower to decode.
- **Resize:** each source size shrunk to 640x360 with four interpolation modes: `INTER_NEAREST`, `INTER_LINEAR`, `INTER_AREA` and `INTER_CUBIC`. 10 warm-up and 100 timed resizes, best of 3 medians.
- **Decode:** `cv2.imdecode` of an in-memory JPEG (quality 90) and PNG of each frame size. 3 warm-up runs, then 30 timed for JPEG and 15 for PNG, best median.
- **Convert:** on a 640x640 image, BGR to RGB with `cv2.cvtColor`, and conversion to a float32 array scaled by 1/255 in channel-first layout (transpose, add the batch axis, copy).

## Results

![Grouped bar chart of OpenCV resize time to 640x360. At 1280x720: nearest 0.47 ms, linear 0.36, area 0.37, cubic 1.23. At 1920x1080: nearest 0.52, linear 0.86, area 4.56, cubic 1.96. At 3840x2160: nearest 0.47, linear 0.95, area 13.0, cubic 2.64.](img:yolo-preprocessing-cost-resize-and-decode.png "Best median per setting; bus.jpg upscaled to each size. One laptop CPU.")

Resize to 640x360, in milliseconds:

| Source | NEAREST | LINEAR | AREA | CUBIC |
|---|---|---|---|---|
| 1280x720 | 0.47 | 0.36 | 0.37 | 1.23 |
| 1920x1080 | 0.52 | 0.86 | 4.56 | 1.96 |
| 3840x2160 | 0.47 | 0.95 | 13.0 | 2.64 |

Decode and file size (in-memory, upscaled bus.jpg):

| Source | JPEG decode (ms) | PNG decode (ms) | JPEG size (KB) | PNG size (KB) |
|---|---|---|---|---|
| 1280x720 | 6.21 | 19.23 | 280 | 1481 |
| 1920x1080 | 10.29 | 39.51 | 502 | 2800 |
| 3840x2160 | 39.6 | 160.24 | 1296 | 7951 |

Conversion at 640x640: BGR to RGB took 0.43 ms, and conversion to a float32 channel-first array took 5.88 ms.

## What it shows

**INTER_AREA gets expensive as the frame grows.** At 720p it was as cheap as linear (0.37 against 0.36 ms). At 1080p it took 4.56 ms, which is 5.3 times linear (4.56 divided by 0.86). At 4K it took 13.0 ms, 13.7 times linear (13.0 divided by 0.95). Nearest stayed around 0.5 ms at every size. OpenCV's [documentation](https://docs.opencv.org/5.0/main_modules/imgproc_transform.html) describes `INTER_AREA` as resampling using the pixel area relation and a preferred method for image decimation because it gives moire-free results, which is why people reach for it when shrinking. It does not tell you the cost. Why it is this much slower here I did not test. A likely reason is that it reads and averages every source pixel that falls into each output pixel, so the work grows with the source size, while linear reads only a few neighbours. That is an explanation, not something I verified.

**Does 13 ms matter?** Against a forward pass of roughly 125 ms, 13 ms is about 10 percent of the frame. At 1080p, 4.56 ms is under 4 percent. At 720p it is nothing. If you feed 4K frames to a CPU model, the resize mode is a real choice, not a detail.

**There is a quality trade-off I did not measure.** Nearest and linear are cheap when shrinking by a large factor, but they can alias thin lines and small objects. I did not run accuracy tests, so I cannot tell you how much that changes detection results. See [preprocessing mismatches that cost accuracy](post:preprocessing-mismatches-that-cost-accuracy) before you swap the resize mode, because a mode different from the one the model was trained with can change results.

**PNG is slow and big next to JPEG.** The PNG decode took 3.1 times as long as JPEG at 720p (19.23 divided by 6.21), 3.8 times at 1080p and 4.0 times at 4K (160.24 divided by 39.6). The file was 5.3, 5.6 and 6.1 times larger (for example 7951 KB against 1296 KB at 4K). With the caveat about the upscaled test frames, the direction is clear: PNG costs much more per frame to read and store. A 4K PNG took about 160 ms to decode, which is longer than the model forward pass.

**Decode already takes a visible slice.** A 1080p JPEG took about 10.3 ms to decode, about 8 percent of a 125 ms forward pass, before any resizing. If you read frames from a camera, decode is also where [reading RTSP streams with OpenCV](post:read-rtsp-streams-with-opencv) spends time, and [hardware decoding](post:hardware-video-decoding-on-edge) can take it off the CPU.

**Conversion is not free either.** The float32 conversion (5.88 ms at 640x640) costs more than BGR to RGB (0.43 ms) and more than a 1080p linear resize. It makes a copy of a 640x640x3 float array, about 4.7 MB. As a rough sum for one 1080p JPEG frame with linear resize, RGB swap and float conversion: 10.29 + 0.86 + 0.43 + 5.88 is about 17.5 ms. This is my own addition of separate measurements taken at different sizes, so call it a rough figure of about 17 ms against a 122 to 155 ms forward pass.

## What to do with this

- **Measure each step in your own pipeline.** The method in [measuring FPS and latency correctly](post:measuring-fps-and-latency-correctly) works for preprocessing too.
- **For big frames, compare resize modes on your own data.** Check both speed and detections. At 1080p and 4K, `INTER_AREA` cost 4.56 and 13.0 ms here, and `INTER_LINEAR` was under 1 ms.
- **Prefer a substream or lower resolution if you do not need 4K.** The decode and resize costs both shrink. The trade-offs are in [main stream or substream for analytics](post:main-stream-or-substream-for-analytics).
- **Do not store frames as PNG just in case**, unless you need lossless. Read speed and size both suffered in this test.
- **Think about the whole frame.** The baseline is in [how many FPS YOLO gets on a CPU](post:yolo-cpu-fps-measured-on-a-laptop), and [thread counts](post:yolo-cpu-threads-how-many) show what the forward pass itself can gain. A [threaded capture pipeline](post:yolo-threaded-capture-pipeline-measured) can hide decode time behind inference.

## Limits of this test

- **Synthetic frames.** Upscaled bus.jpg is smooth and has no sensor noise, so JPEG and PNG decode times and sizes will differ on real footage. The resize and conversion timings should transfer better.
- **One laptop CPU and one OpenCV build** (5.0.0). OpenCV can use different code paths and thread counts elsewhere, and I did not control the number of OpenCV threads.
- **The target size was 640x360, not letterboxed 640x640**, and I did not time Ultralytics' own preprocessing code.
- **No accuracy measured.** I only timed the steps.
- **Noise:** other programs were running, so compare ratios within this post rather than treating any number as exact.

## Run it yourself

The script is [week_suite.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/week_suite.py) (the `preprocess_cost` experiment), and the raw numbers are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_2026-12-25) as `preprocess_cost.json`. Replace the upscaled test image with a real frame from your camera to get decode numbers you can trust.

## Summary

On a Ryzen 5 4600H, resizing to 640x360 cost under 1 ms for nearest and linear at every size, but `INTER_AREA` grew from 0.37 ms at 720p to 4.56 ms at 1080p and 13.0 ms at 4K. JPEG decoding of a 1080p frame took about 10 ms and PNG about 40 ms, though my test frames were upscaled and decode times are indicative only. Float conversion at 640x640 took 5.9 ms. Together, preprocessing can add roughly 17 ms to a frame that costs 122 to 155 ms in the model, so time it before you tune the model.

## Related reading

- [What a BGR and RGB Mix-up Costs a YOLO Model](post:grayscale-and-swapped-rgb-yolo-accuracy)
- [JPEG vs PNG vs WebP in OpenCV: Speed and File Size](post:jpeg-png-webp-speed-and-size-opencv)
- [Letterbox or Stretch? Measuring the Resize Choice for YOLO](post:letterbox-vs-stretch-resize-yolo)
- [Which OpenCV Resize Interpolation Should Feed YOLO?](post:resize-interpolation-effect-on-yolo)
