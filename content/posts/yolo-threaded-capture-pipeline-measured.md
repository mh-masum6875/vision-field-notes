---
title: "Does a Separate Capture Thread Speed Up a YOLO Pipeline? Measured"
description: "A capture thread feeding YOLO11s in ONNX Runtime ran at about 10 FPS against 9 FPS for a plain loop on a laptop CPU. A small gain, and why it is small."
category: "Edge Hardware and Deployment"
date: 2026-12-31
tags: [yolo, cpu, benchmark, threading, opencv, onnx-runtime, pipeline]
---

A common tip for video pipelines is to read frames in a separate thread so decoding overlaps with inference. It sounds like free speed. I wanted to know how much it gives on a CPU-only laptop, so I ran the same clip through a plain loop and through a capture thread and compared the frame rates.

The short answer from this test: a gain of about 0.9 FPS on a base of about 9, and the repeats are close enough that I would not call it solid. The longer answer is about why, and about the cases where a capture thread matters a lot more than this test shows.

## What I measured

- **Machine:** AMD Ryzen 5 4600H laptop (6 cores, 12 threads), Windows 11, CPU only (the laptop's RTX 3050 was not used). Ultralytics 8.4.214 and ONNX Runtime 1.32.0 (the model was exported with Ultralytics; inference ran directly in ONNX Runtime).
- **Model:** YOLO11s exported to ONNX at 480 x 480, ONNX Runtime with 4 intra-op threads.
- **Input:** a 1080p H.264 test pattern clip made with ffmpeg, 12 seconds, 300 frames, read from a file. Not camera footage.
- **Sequential loop:** `cap.read()`, resize to 480, convert to RGB and float, run the model, repeat.
- **Threaded version:** a producer thread does `cap.read()` plus the same resize and conversion and puts the result in a queue of 8 frames. The main thread takes frames from the queue and runs the model.
- **Method:** one warm-up pass of each version, then three timed passes of each, sequential first and then threaded. The figure is frames per second over the whole clip. There is no detection post-processing, only the forward pass.
- **Caveat:** one laptop, with other programs running, so absolute numbers moved between experiments hours apart. The same YOLO11s forward pass at 640 measured about 154 ms in one experiment and about 156 ms in another. Trust the ratio more than the numbers.

## Results

![Dot plot of frames per second for three repeats each. Sequential: 8.9, 9.1 and 9.4, mean 9.1. Capture thread: 9.6, 9.9 and 10.5, mean 10.0.](img:yolo-threaded-capture-pipeline-measured.png "Three repeats per version, sequential run first and threaded second. One laptop, 1080p H.264 test clip, YOLO11s at 480, ONNX Runtime with 4 threads.")

| Repeat | Sequential (FPS) | Capture thread (FPS) |
|---|---|---|
| 1 | 8.9 | 10.5 |
| 2 | 9.1 | 9.6 |
| 3 | 9.4 | 9.9 |
| Mean | 9.13 | 10.0 |

## What it shows

**The capture thread was faster by about 0.9 FPS, or about 9.5 percent.** The means are 9.13 and 10.0, and 10.0 divided by 9.13 is 1.095. In frame time that is about 109 ms per frame against 100 ms.

**The gain is small compared with the spread.** Paired by repeat number, the gain was 1.6 FPS in repeat 1 but only 0.5 in repeats 2 and 3. The lowest threaded result (9.6) is only 0.2 FPS above the best sequential result (9.4). The two groups do not overlap, but with three repeats each I would not treat a 0.2 FPS gap as proof. There is also an order effect I did not control: all sequential runs happened before all threaded runs. If background load changed in between, that alone could move the numbers a little.

**Why it is small is something I did not isolate.** These are likely explanations, not tested ones:

- **Decode is a small part of each frame here.** In [the OpenCV decode test](post:opencv-video-decode-speed-h264-h265), reading a 1080p H.264 frame took about 5 ms and a read plus resize about 6.6 ms, while the whole pipeline takes about 100 ms per frame. The thread can only hide the part that is not inference, so the most it can save is in the order of 10 ms, or about 10 percent. The measured gain, about 9 ms per frame, is in that range.
- **The threads compete for cores.** ONNX Runtime was using 4 threads, and the capture thread needs a core too (and OpenCV and ffmpeg may start decoder threads of their own, which I did not check). On a 6-core CPU with the model using most of them, a second busy thread is not free. See [how many threads YOLO needs](post:yolo-cpu-threads-how-many) for how the model alone scales.
- **The Python GIL probably is not the limit.** The GIL lets only one thread run Python code at a time, but native code can release it. OpenCV's Python wrapper has a macro that releases the GIL around native calls, and I could see it in the source of OpenCV 2.4 and 4.10 [in this file](https://sources.debian.org/src/opencv/4.10.0%2Bdfsg-7/modules/python/src2/cv2_util.cpp). I did not check OpenCV 5.0.0, which I used, and I did not verify the same thing for ONNX Runtime. So "the GIL is released during `cap.read()` and `session.run()`" is my assumption, not a tested fact. The [Python documentation](https://docs.python.org/3/glossary.html#term-global-interpreter-lock) describes the GIL itself.

## When a capture thread matters for real

This test reads a file, and a file never makes you wait. A network stream does, and that is where I would expect a reader thread to matter more:

- **Delay build-up.** If the camera sends 25 frames per second and your loop handles 10, a plain loop falls further behind every second. A reader thread that keeps only the latest frame keeps the delay bounded, at the cost of dropping frames. [Reading RTSP Streams with OpenCV and FFmpeg](post:read-rtsp-streams-with-opencv) works through this with the 25 versus 10 example, computed from the numbers and not measured.
- **Slow or stalled reads.** A blocking `read()` on a flaky network can stop your whole loop. A separate reader can notice, reconnect and report health while the model keeps working on the last frame. See [Handling RTSP Dropouts and Reconnects](post:handling-rtsp-dropouts-and-reconnects).
In those cases the benefit is lower delay and fewer stalls, not a higher frame rate. My test did not measure either.

## What to do with it

- **Do not add a thread expecting a large speedup on a CPU.** If the model takes 100 ms per frame and decode takes 5, the best case is a gain in the order of 5 to 10 percent.
- **Add one for network streams,** for latency control and reconnect handling, and measure the delay and dropped frames, not only FPS.
- **Measure before and after,** with several repeats and alternating the order if you can. [Profiling a Python Vision Pipeline](post:profiling-a-python-vision-pipeline) shows how to find where the time goes first. For how decode relates to detector speed, see [how many FPS YOLO gets on a CPU](post:yolo-cpu-fps-measured-on-a-laptop).

## Limits of this test

- One clip, one model size, one input size (480), one thread setting (4), one laptop.
- A file, not a live stream. No network, no dropped frames, no reconnects.
- Three repeats each, sequential before threaded. No statistical test.
- The threaded producer also did the resize and conversion, not only the decoding, so the thread overlapped slightly more than decode.
- Forward pass only. Box decoding, NMS and tracking would add time to the main thread and change the balance.
- I did not test a latest-frame reader, a queue of different size, or different thread counts.
- No accuracy was measured.

## Run it yourself

The script is [week_suite.py in the blog's repository](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/week_suite.py), and the raw numbers are in [the results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_2026-12-25) as `threaded_pipeline.json`. The function `threaded_pipeline` contains both loops. To compare on your own machine, swap in your own clip, alternate the order of the two versions, and take more than three repeats.

## Summary

On a 6-core laptop CPU, a capture thread feeding YOLO11s at 480 in ONNX Runtime gave about 10.0 FPS against 9.1 for a plain loop, a gain of about 9.5 percent that is close to the repeat noise. The likely reason is that decoding is only a small part of each frame and the threads share the same cores. The case for a capture thread is stronger on network streams, where it controls delay and survives stalls, and that is not what this test measured.

## Related reading

- [MJPEG vs H.264: File Size and Decode Cost, Measured](post:mjpeg-vs-h264-size-decode-cost)
- [GPU Video Pipeline: Where the FPS Actually Goes](post:gpu-video-pipeline-fps-reader-thread)
