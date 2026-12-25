---
title: "How Fast Does OpenCV Decode 1080p, 720p and 360p H.264 and H.265?"
description: "OpenCV VideoCapture read speed on a Ryzen 5 laptop: 194 FPS at 1080p H.264, 402 at 720p, 2,131 at 360p, with and without a resize, and what it means for YOLO."
category: "Edge Hardware and Deployment"
date: 2026-12-31
tags: [opencv, video-decoding, h264, h265, yolo, cpu, benchmark]
---

Before a detector sees a frame, something has to decode it. People often assume that decoding is cheap and the model is the whole cost, or the other way round. I measured how fast `cv2.VideoCapture` reads video on one laptop, so the decode cost has a number next to the detector cost.

One warning first. The clips here are test pattern videos made with ffmpeg, not camera footage, and they are read from a file on disk. This tells you roughly what decoding costs on this CPU. It does not tell you how a live camera stream behaves, because a live stream adds network delay, jitter and lost packets that a file does not have.

## What I measured

- **Machine:** AMD Ryzen 5 4600H laptop (6 cores, 12 threads), Windows 11, no GPU used for decoding. OpenCV 5.0.0, as reported by `cv2.__version__`.
- **Clips:** four files made with ffmpeg's `testsrc2` pattern, 12 seconds at 25 fps, so 300 frames each: 360p H.264 (1 Mbit/s requested), 720p H.264 (3 Mbit/s), 1080p H.264 (6 Mbit/s) and 1080p H.265 (6 Mbit/s). File sizes were 1.42, 4.37, 8.74 and 8.7 MB.
- **Method:** `cap.read()` in a loop until the end of the file, counting frames per second. Two modes: read only, and read plus `cv2.resize` to 640 x 360. Each mode was run three times per clip; I report the best run and the worst run.
- **Caveat:** this is one laptop and other programs were running, so absolute times moved between experiments hours apart. The same YOLO11s ONNX forward pass at 640 measured about 154 ms in one experiment and about 156 ms in another, and 140 ms in a third. Trust ratios and shapes more than single numbers.

## Results

![Grouped bar chart on a log scale of OpenCV frames per second. Read only: 2131 at 360p H.264, 402 at 720p, 194 at 1080p H.264 and 174 at 1080p H.265. Read plus resize to 640x360: 1851, 327, 152 and 146.](img:opencv-video-decode-speed-h264-h265.png "Best of three runs per bar; the whisker goes down to the worst run. Test pattern clips from ffmpeg, read from a file, one laptop.")

| Clip | Read only, best (worst) FPS | Read + resize, best (worst) FPS | Time per frame, read only |
|---|---|---|---|
| 360p H.264 | 2,131 (1,938) | 1,851 (1,748) | 0.47 ms |
| 720p H.264 | 402 (395) | 327 (314) | 2.49 ms |
| 1080p H.264 | 194 (185) | 152 (141) | 5.15 ms |
| 1080p H.265 | 174 (168) | 147 (134) | 5.76 ms |

The last column is 1000 divided by the best read-only FPS.

## What it shows

**Decode cost grows a bit faster than the pixel count.** 1080p has 9 times the pixels of 360p, and the read-only speed was 11 times lower (2,131 against 194). 720p has 4 times the pixels of 360p, and the speed was 5.3 times lower (2,131 against 402). The clips also differ in bitrate, which I set differently for each size, so this is not a clean pixel-only comparison.

**H.265 was about 10 percent slower than H.264 at 1080p.** 174 against 194 FPS read only, which is 0.90 times. The worst H.264 run (185) was still above the best H.265 run (174), so the gap is larger than the run to run noise in this test. With the resize included, the two overlap (H.265 134 to 147, H.264 141 to 152), so I would not call that case a difference. This is one encoder setting on a synthetic clip. H.265 is usually chosen for storage and bandwidth; on this evidence the extra decode time was small.

**Resizing 1080p frames cost about 1.4 ms each.** Read plus resize at 1080p H.264 ran at 152 FPS, which is 6.6 ms per frame, against 5.15 ms read only. At 720p the resize added about 0.6 ms, and at 360p, where the target size equals the frame size, about 0.07 ms. For a 1080p source, shrinking early is not free, but it is small next to the model. The cost of the other pre-processing steps is in [YOLO Pre-processing Cost: Resize and Decode](post:yolo-preprocessing-cost-resize-and-decode).

**Decode is fast compared with the detector.** In [How Many FPS YOLO Gets on a CPU](post:yolo-cpu-fps-measured-on-a-laptop), YOLO11s in PyTorch ran at about 6 FPS at 640 and 10 at 480. In the ONNX Runtime test for [graph optimisation](post:onnx-runtime-graph-optimization-options-measured), the best median forward pass at 640 was 140 ms. A 1080p H.264 frame decoded and resized took 6.6 ms, about 5 percent of that 140 ms. Decode speed in these tests was roughly 20 times the detector speed (194 FPS against about 9 FPS for the pipeline in [the threaded capture test](post:yolo-threaded-capture-pipeline-measured)).

## What to do with it

- **Do not start by optimising decode when the model runs at 10 FPS.** If your detector is at 5 to 20 FPS on a CPU, a 1080p H.264 stream decoded at 150 or more FPS is not your bottleneck. Profile first, as in [Profiling a Python Vision Pipeline](post:profiling-a-python-vision-pipeline).
- **Decode cost does add up across streams.** As a rough upper bound, 194 FPS of 1080p decode is about 7.8 streams at 25 FPS. I did not test several streams at once, and I do not know how many cores one decode used here, so treat that as arithmetic, not a measured capacity. If you want to know, run several readers at the same time and look at the total.
- **A substream lowers decode cost at the source.** A 720p stream decoded about twice as fast as 1080p in this test (402 against 194). Whether the lower resolution is enough for your objects is the question in [Main Stream or Substream for Analytics](post:main-stream-or-substream-for-analytics).
- **If decode becomes the limit,** look at hardware decoding, covered in [Hardware Video Decoding on Edge Devices](post:hardware-video-decoding-on-edge). It matters most on small boards where the CPU is slow and the model runs on an accelerator.
- **For live cameras, test the real stream.** Reading from RTSP is different from reading a file; see [Reading RTSP Streams with OpenCV and FFmpeg](post:read-rtsp-streams-with-opencv).

## Limits of this test

- The clips are ffmpeg test patterns. Real footage has noise, motion and scene changes that change the decode cost.
- It reads from a file. No network, no jitter, no packet loss, no RTSP.
- Software decoding only, on one CPU. I did not test hardware decoders.
- OpenCV picks its own backend and decoder threads. I did not control or inspect them, so I cannot say how many cores each decode used.
- Three runs per setting. The best-to-worst spread was small for 720p and 1080p H.264 read only (395 to 402, 185 to 194) and wider for 360p (1,938 to 2,131).
- No accuracy was measured. This post is about speed only.

## Run it yourself

The script is [week_suite.py in the blog's repository](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/week_suite.py), and the raw numbers are in [the results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_2026-12-25) as `video_decode.json`. It needs `ffmpeg` on the path to make the clips, plus `opencv-python`, `onnxruntime`, `torch` and `ultralytics` for the other experiments in the same file. To time your own footage, replace the clip path and keep the loop: `cap.read()` until it returns false, then divide the frame count by the elapsed time.

## Summary

On this laptop, `cv2.VideoCapture` read 1080p H.264 test clips at about 194 FPS, 720p at about 402 and 360p at about 2,131. H.265 at 1080p was about 10 percent slower than H.264 when only reading. Resizing a 1080p frame to 640 x 360 added about 1.4 ms. Next to a YOLO forward pass of 100 ms or more on a CPU, decoding was a small part of the frame time here. Live streams will behave differently, so check your own source before you rely on these numbers.

## Related reading

- [NVDEC Was Not Always Faster Than the CPU](post:nvdec-vs-cpu-video-decode-rtx-3050)
- [MJPEG vs H.264: File Size and Decode Cost, Measured](post:mjpeg-vs-h264-size-decode-cost)
