---
title: "Frame Skipping: What It Does to Tracking and Counts"
description: "Processing every Nth frame saves compute but lowers box overlap. When trackers start losing objects, and how to choose a stride."
category: "Video Analytics"
date: 2026-12-06
updated: 2026-12-25
tags: [tracking, frame-skipping, vid-stride, compute, video-analytics]
---

When a pipeline cannot keep up with the camera, the easiest fix is to process only every second or third frame. Ultralytics exposes this as the `vid_stride` argument: the docs describe it as the frame stride for video inputs, which skips frames to speed up processing at the cost of temporal resolution, and the default of 1 processes every frame. Other tools have the same idea.

<figure style="max-width:315px;margin:1.5rem auto;text-align:center"><iframe width="315" height="560" src="https://www.youtube-nocookie.com/embed/SgkXvCZYBTg" title="Watch: what skipping frames does to tracking" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border:0;max-width:100%"></iframe><figcaption>Watch: what skipping frames does to tracking. <a href="https://www.youtube.com/@easiesttech6875">More on YouTube</a> or <a href="https://www.facebook.com/easiesttech/">follow Easiest Tech on Facebook</a></figcaption></figure>

For plain detection this is often harmless. For tracking and counting it changes the maths the tracker relies on, and the damage depends on how fast things move. This post shows why with simple geometry, so you can estimate a safe stride before testing on real footage.

## What the tracker needs

Most trackers match a new detection to an existing track mainly by how much the boxes overlap, usually the IoU between the predicted position of a track and the new box. If you want a refresher on IoU, see [IoU and Non-Maximum Suppression](post:iou-and-nms-explained). When an object moves so far between two processed frames that its old and new boxes barely overlap, the match fails, the old track is lost, and a new ID is created. That is the same symptom as in [Tracker ID Switches and Double Counting](post:tracker-id-switches-and-double-counting), and the usual consequence is a count that is too high.

## A small calculation

Take a box of width w and height h that moves sideways by d pixels between two processed frames. The overlap is (w - d) * h and the union is 2 * w * h minus the overlap, so:

```
IoU = (w - d) / (w + d)        (for d < w)
```

If the object moves v pixels per frame and you process every Nth frame, then d = v * N. The figure plots this for three cases.

![IoU between consecutive processed frames against stride for three moving objects](img:frame-skipping-and-tracking-iou.png)

Some readings from the same formula:

- A person 60 px wide who moves 4 px per frame has an IoU of about 0.5 at stride 5 and about 0.2 at stride 10.
- The same person moving 10 px per frame (faster walking, or a closer camera) is already at 0.5 at stride 2 and has no overlap at all from stride 6.
- A car 160 px wide moving 10 px per frame holds an IoU of about 0.6 at stride 4.

These are pure geometry on a rectangle moving in a straight line. No detector was involved and the numbers are not a benchmark. In practice trackers use a motion model (a Kalman filter in the SORT family) to predict where the object will be, which makes matching more forgiving than the raw IoU suggests, and some trackers add appearance features. Still, the trend is the same: the larger the stride, the less margin you have, and the narrower the object, the faster it runs out.

## Why width matters so much

Overlap depends on distance moved relative to the box width. Narrow objects such as people seen from the side lose overlap quickly. Wide objects such as cars survive larger strides. A scene with both has to be set for the narrow, fast one.

Speed in pixels per frame is something you can measure. Take two consecutive frames from your footage, note how far a typical object's box centre moves, and multiply by the stride you are considering. If that distance gets near half the box width, expect trouble.

## Stride is also a time gap

Convert the stride to seconds: stride divided by frame rate. At 25 fps, stride 5 means 0.2 seconds between processed frames. Several other settings are counted in frames and quietly change meaning when you skip. For instance, the Ultralytics tracking docs state that `track_buffer` is a number of frames that lost tracks are kept alive. If your tracker runs on every 5th frame, a buffer of 30 now spans 30 processed frames, which is 6 seconds at 25 fps instead of 1.2. That may help with occlusions or it may merge different people. Check what each frame-based setting means after you change the stride. I only checked the documentation for these two settings; I did not run a tracker with a stride in this post.

Line-crossing counters have a similar problem: with a large stride the object can jump across the line between two processed frames, and the logic that tests "was on one side, now on the other" still works, but the exact crossing time is known only to within the stride. For [dwell time](post:dwell-time-in-video-analytics) and short events that error can be larger than the thing you are measuring.

## Choosing a stride

1. Measure the fastest object you care about, in pixels per frame, on your own footage.
2. Divide the narrowest object width by two and by that speed. That is a rough upper limit for the stride.
3. Run both strides over a recorded clip with known counts (see [Building a Replay Set](post:building-a-replay-set)) and compare counts, not just speed.
4. If the stride you need is too small to meet the compute budget, consider other ways to save: a smaller model, a lower input size, or hardware decoding. [Profiling a Python Vision Pipeline](post:profiling-a-python-vision-pipeline) helps find where the time goes before you throw frames away.

## What a stride actually buys on a CPU

I ran YOLO11n (ONNX Runtime, 640 input) on every Nth frame of a 20 second 1280x720 test pattern clip on a Ryzen 5 4600H laptop (6 cores, 12 threads, CPU only with the laptop's RTX 3050 left unused, Windows 11) with other programs running. Skipped frames were passed over with `grab()`. The times include decode, preprocessing and postprocessing, but no tracker.

| Detector runs on | Detector calls for 500 frames | Source frames per second | Time per source frame |
|---|---|---|---|
| Every frame | 500 | 14.2 | 70.5 ms |
| Every 2nd | 250 | 23.5 | 42.5 ms |
| Every 3rd | 167 | 39.9 | 25.0 ms |
| Every 5th | 100 | 70.9 | 14.1 ms |
| Every 10th | 50 | 130.1 | 7.7 ms |

![Bar chart of source frames handled per second at each stride, with a line at 25 fps](img:frame-skipping-and-tracking-measured.png)

For a 25 fps camera this laptop needed a stride of 3. Stride 2 came close and would still fall further behind every second, which is worse than it sounds on a live stream. Stride 3 at 25 fps is 0.12 seconds between detections, so compare that with the object speeds in your scene using the formula above.

A test pattern has nothing for the detector to find, so a busy scene will add some postprocessing time. Script: [week_suite4.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/week_suite4.py). Numbers: `frame_skipping.json` in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_2026-12-25b).

## A middle path

You do not have to skip evenly. Run the detector on every Nth frame and let the tracker's motion model predict in between, or run a cheap motion check on every frame and trigger the detector only when something moves. Both keep the object's path continuous at a lower cost. Either way, test it with counts from a replay set, since the result depends on your scene.

## Checklist

- Think in seconds between processed frames, not in frames.
- Estimate overlap with IoU = (w - d) / (w + d), where d = speed * stride.
- Size the stride for the narrowest, fastest object.
- Re-check every setting that is counted in frames.
- Compare counts on a replay set before and after.

Primary reference: [Ultralytics predict mode documentation](https://docs.ultralytics.com/modes/predict/).

- [ByteTrack vs BoT-SORT: Tracker Speed by Object Count, Measured](post:bytetrack-vs-botsort-speed-by-object-count)

## Related reading


