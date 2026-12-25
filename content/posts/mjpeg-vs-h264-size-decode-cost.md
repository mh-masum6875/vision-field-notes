---
title: "MJPEG vs H.264: File Size and Decode Cost, Measured"
description: "Four encodes of a 720p test clip: MJPEG files were 2.5 to 12 times larger than H.264 and decoded about half as fast in OpenCV on a Ryzen 5 laptop."
category: "Edge Hardware and Deployment"
date: 2027-01-14
tags: [mjpeg, h264, video-decoding, opencv, bandwidth, benchmark, cameras]
---

Many IP cameras can send MJPEG or H.264, and a lot of advice says one or the other is "better for analytics". I wanted two numbers to go with that advice: how big the video is, and how much CPU time it takes to decode on the receiving PC.

**This test uses files, not live streams.** I did not measure any network delay, camera delay or glass-to-glass latency, and no real camera was involved. I also tried a local RTSP test to time the first frame, but OpenCV never connected within 30 seconds, so I do not report anything from it.

## What I measured

- **Machine:** AMD Ryzen 5 4600H laptop (6 cores / 12 threads), Windows 11, no GPU used for decoding. OpenCV 5.0.0.
- **Source:** a synthetic ffmpeg `testsrc2` test pattern, 1280 x 720 at 25 fps, 10 seconds (250 frames). A test pattern is not camera footage, so the bitrates below are only indicative. Real scenes with noise, motion and detail would give different sizes.
- **Four encodes** with ffmpeg: H.264 at a 3 Mbit/s target, H.264 at 1 Mbit/s (both `libx264`, `veryfast` preset), MJPEG at quality 3 and MJPEG at quality 8 (ffmpeg `-q:v`, where a lower number means higher quality). The H.264 files are `.mp4`, the MJPEG files `.avi`.
- **Decode speed:** `cap.read()` in a loop to the end of the file, three runs per file. I report the best and the worst run.
- **Quality:** PSNR against the source, as computed by ffmpeg. PSNR is a rough pixel-difference measure, not a measure of how detection accuracy would change.
- **Caveat:** other programs were running, so absolute speeds drift. See the note on a second run below.

## Results

![Two bar charts for four encodes of a 720p25 test clip. Bitrate: H.264 3M 3.0 Mbit/s, H.264 1M 1.0, MJPEG q3 12.1, MJPEG q8 7.4. Decode speed in OpenCV, best run: H.264 3M 232 frames per second, H.264 1M 223, MJPEG q3 113, MJPEG q8 137, with whiskers down to the worst run.](img:mjpeg-vs-h264-size-decode-cost.png "One run of tools/bench/week_suite3_mjpeg_h264.py. Synthetic test pattern read from files with OpenCV, one laptop. Whiskers go down to the worst of three runs.")

| Encode | File (MB) | Bitrate (Mbit/s) | Decode FPS, best (worst) | PSNR vs source (dB) |
|---|---|---|---|---|
| H.264 3M | 3.62 | 3.0 | 231.5 (209.1) | 44.7 |
| H.264 1M | 1.20 | 1.0 | 223.4 (176.8) | 37.9 |
| MJPEG q3 | 14.43 | 12.1 | 113.4 (95.8) | 47.7 |
| MJPEG q8 | 8.87 | 7.4 | 137.2 (131.5) | 40.4 |

## What it shows

**MJPEG was much larger.** For the higher-quality pair, MJPEG q3 was 12.1 Mbit/s against 3.0 for H.264 3M, about 4 times as much. MJPEG q8 (7.4 Mbit/s) had a lower PSNR than H.264 3M (40.4 dB against 44.7 dB) at about 2.5 times the bitrate. So here H.264 gave better pixel quality for a smaller file than MJPEG q8. The two sets were not matched exactly: MJPEG q3 had the highest PSNR of all (47.7 dB), and H.264 1M (37.9 dB) was the lowest. I did not tune any of them to equal quality, so read the table as four points, not as a controlled comparison.

**H.264 decoded about 1.7 to 2 times faster than MJPEG here.** H.264 3M at 231.5 FPS against 113.4 for MJPEG q3 is 2.0 times, and against 137.2 for MJPEG q8 it is 1.7 times. This surprised me, because MJPEG is often described as the cheap one to decode. I did not investigate why. Possible reasons, all untested: the MJPEG frames here carry a lot more data per frame to decode, and OpenCV's decoder path and the container may differ. Treat this as a result for this OpenCV build and these files only.

**All four decoded far faster than a 25 fps stream needs.** At 25 fps the slowest file (about 96 FPS in its worst run) has nearly four times the speed required. For one 720p stream, decoding is not the bottleneck on this laptop; the detector is, at roughly 150 ms per frame as in [How Many FPS YOLO Gets on a CPU](post:yolo-cpu-fps-measured-on-a-laptop). With many streams on one machine the share adds up, which is the point of [Scaling to Hundreds of Camera Streams](post:scaling-to-hundreds-of-camera-streams).

## An earlier run drifted by 1.8 times

I ran the same script earlier, and the numbers are not in the saved JSON. They come from the console log. In that run decode speed was about 407 FPS (H.264 3M), 409 (H.264 1M), 214 (MJPEG q3) and 254 (MJPEG q8). That is about 1.8 times higher for all four than the run above (the ratios are 1.76, 1.83, 1.89 and 1.85). So absolute speed moved a lot between two runs on the same laptop, most likely because other programs were using the CPU at different times. The ranking was the same both times: H.264 faster than MJPEG, and MJPEG q8 faster than q3. That is why I trust the ordering and the rough 2 times gap more than any single FPS value.

## MJPEG and H.264 in general

This section is general background, not something I measured.

MJPEG compresses every frame on its own as a JPEG image. Wikipedia's [Motion JPEG article](https://en.wikipedia.org/wiki/Motion_JPEG) calls it an "intraframe-only" scheme, says its compression efficiency is limited to about 1:20 or lower while interframe codecs such as H.264 reach 1:50 or better, and notes it gives random access to any frame. H.264 is an inter-frame codec: it predicts frames from earlier ones using motion compensation, and the [H.264 article](https://en.wikipedia.org/wiki/Advanced_Video_Coding) says it can often match older MPEG-2 quality at half the bit rate or less. My file sizes are consistent with that direction.

What that means for an analytics camera, in general terms:

- **Bitrate and bandwidth:** a smaller stream means less load on the network and less storage per camera. With 20 cameras, 12 Mbit/s each is 240 Mbit/s on the network, against 60 Mbit/s at 3 Mbit/s each. These are example calculations from my test bitrates, not real camera numbers.
- **Seeking and independent frames:** because every MJPEG frame stands alone, you can grab or drop any frame. In H.264 a frame can depend on earlier ones, so decoding usually has to start from a full reference frame. This matters if you skip frames (see [Frame Skipping and Tracking](post:frame-skipping-and-tracking)) or reconnect to a stream.
- **Latency:** I did not measure it. In general, the extra frame dependencies in H.264 can add delay at the encoder and decoder, depending on its settings, and MJPEG avoids that. Whether that matters depends on your alert deadline; test it with your camera.

## What to do with this

- **Prefer H.264 (or H.265) for most analytics streams** unless you have a reason for MJPEG, because on this test it was smaller and, with OpenCV, faster to decode. [Main Stream or Substream for Analytics?](post:main-stream-or-substream-for-analytics) covers the other big lever, stream resolution.
- **Check your own camera's real bitrate.** My test pattern is synthetic. Record a minute of your scene at each setting and look at the file size.
- **Time decoding on your own machine with your own files.** [OpenCV Video Decode Speed, H.264 and H.265](post:opencv-video-decode-speed-h264-h265) has the same kind of test for resolutions. For a live camera see [Reading RTSP Streams with OpenCV](post:read-rtsp-streams-with-opencv), and for offloading decode to hardware see [Hardware Video Decoding on Edge Devices](post:hardware-video-decoding-on-edge).
- **Judge by the whole pipeline.** Decode is one part; the network and the detector often matter more.

## Limits of this test

- Files, not streams. No network, no camera, no latency, no packet loss.
- A synthetic test pattern, which is not typical of camera footage.
- One laptop, one OpenCV build, CPU decoding only, and the speeds drifted by about 1.8 times between two runs.
- The four encodes are not matched for quality.
- I did not test how detection accuracy changes with compression.

## Run it yourself

The script is [week_suite3_mjpeg_h264.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/week_suite3_mjpeg_h264.py) and the saved numbers are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_2027-01-04) (`mjpeg_vs_h264.json`). It needs `ffmpeg` on your path and `opencv-python`:

```
python week_suite3_mjpeg_h264.py workdir results_folder
```

## Summary

For a synthetic 720p25 clip, MJPEG files were 2.5 to 12 times the bitrate of the H.264 files (7.4 and 12.1 Mbit/s against 1.0 and 3.0) and decoded about half as fast in OpenCV (113 and 137 FPS against 223 and 232). Absolute speeds drifted by about 1.8 times between two runs, the ranking did not, and none of this covers live streams or latency.

## Related reading

- [How Many 1080p Streams Can One Laptop CPU Decode?](post:how-many-1080p-streams-can-a-cpu-decode)
