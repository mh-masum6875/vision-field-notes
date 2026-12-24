---
title: "ByteTrack vs BoT-SORT: Tracker Speed by Number of Objects, Measured"
description: "Tracker update time for ByteTrack and BoT-SORT with 5 to 200 simulated objects: BoT-SORT's default motion compensation adds about 11 ms per frame on this laptop."
category: "Video Analytics"
date: 2027-01-10
tags: [tracking, bytetrack, botsort, benchmark, cpu, latency, ultralytics]
---

When people compare trackers they usually talk about accuracy. I wanted a simpler number: how many milliseconds does the tracker itself cost per frame, and how does that change when the scene gets crowded? Is the tracker ever a real part of the frame budget next to the detector?

One thing to be clear about before any numbers: **this test uses simulated detections, not real video and not a detector.** I generated boxes with a script and timed only the tracker. It tells you about cost. It cannot tell you which tracker follows people better.

## What I measured

- **Machine:** AMD Ryzen 5 4600H laptop (6 cores / 12 threads), Windows 11, CPU only (the laptop's RTX 3050 was not used). Ultralytics 8.4.214, using its `BYTETracker` and `BOTSORT` classes with the settings from the shipped `bytetrack.yaml` and `botsort.yaml`.
- **The simulation:** N objects move as a random walk with slow drift across a 1280 x 720 frame, for 300 frames. Each frame, every object is detected with probability 0.9, so 10 percent of detections drop out at random. The box centres and sizes get small Gaussian jitter. On top of that, 2 false boxes appear at random places each frame, with low confidence (0.25 to 0.5). There is no detector, no real video and no appearance information.
- **What was timed:** only the call to `tracker.update()`. The first 10 frames are dropped. The detector, drawing and everything else are not in these numbers.
- **Three setups:** ByteTrack with its default settings, BoT-SORT with `gmc_method: none`, and BoT-SORT with its default `gmc_method: sparseOptFlow`.
- **Object counts:** 5, 20, 50, 100 and 200. Each point is three repeats. The table shows the repeat with the lowest median, and the chart's shaded band reaches up to the highest median of the three.
- **Caveat:** other programs were running on the laptop, so absolute times drift. Trust the shape and the ratios more than any single value.

## Results

![Line chart of tracker update time in milliseconds against simulated objects per frame. ByteTrack: 1.4 ms at 5 objects, 3.1 at 20, 7.5 at 50, 14.0 at 100, 30.9 at 200. BoT-SORT with gmc none: 1.9, 3.6, 6.9, 13.4, 27.2. BoT-SORT default: 13.3, 14.5, 18.5, 25.5, 34.1.](img:bytetrack-vs-botsort-speed-by-object-count.png "Median tracker.update() time on simulated detections. The band reaches to the worst of three repeats. One laptop, simulated boxes, no detector.")

| Objects | ByteTrack (ms) | BoT-SORT, gmc none (ms) | BoT-SORT, default (ms) | Default minus gmc none (ms) |
|---|---|---|---|---|
| 5 | 1.4 | 1.9 | 13.3 | 11.4 |
| 20 | 3.1 | 3.6 | 14.5 | 10.9 |
| 50 | 7.5 | 6.9 | 18.5 | 11.5 |
| 100 | 14.0 | 13.4 | 25.5 | 12.1 |
| 200 | 30.9 | 27.2 | 34.1 | 6.9 |

## What it shows

**Cost grows roughly in a straight line with the number of objects.** From 20 to 200 objects, ByteTrack went from 3.1 to 30.9 ms. That is about 0.15 ms per extra object. BoT-SORT with `gmc_method: none` is about 0.13 ms per object over the same range. The default BoT-SORT looks flatter (about 0.1 ms per object from 5 to 200), only because it starts from a large base.

**The default BoT-SORT has a big, nearly fixed cost.** With 5 objects it needed 13.3 ms per frame, while ByteTrack needed 1.4 ms. The gap to the same BoT-SORT with motion compensation turned off was between 11 and 12 ms for 5 to 100 objects. That is a cost you pay even for an almost empty scene. It does not depend on how many objects there are, which is what you would expect from something that looks at the whole image rather than at each box. At 200 objects the gap shrank to 6.9 ms. I did not investigate why, and with other programs running I would not read much into that one point.

**With motion compensation off, BoT-SORT cost about the same as ByteTrack.** The two were within about 0.5 ms of each other up to 20 objects. At 200 objects it was 27.2 against 30.9 ms. The spread between repeats is larger than some of these gaps (the worst ByteTrack repeat at 200 objects had a median of 38.7 ms), so I would call them equal in cost.

**Compared with the detector, the tracker is usually small, but not always.** In my earlier ONNX Runtime tests, YOLO11s at 640 took about 147 to 155 ms per frame on this laptop (the setup is in [How Many FPS YOLO Gets on a CPU](post:yolo-cpu-fps-measured-on-a-laptop)). Against that, ByteTrack at 20 objects (3 ms) is about 2 percent of the frame, and the default BoT-SORT at 20 objects (14.5 ms) is about 10 percent. At 200 objects, any of the three costs 27 to 34 ms, which is around a fifth of the detector time. On a faster detector or an accelerator, the tracker would be a larger share.

## What global motion compensation is

BoT-SORT adds two things to ByteTrack: camera-motion compensation and optional appearance matching (ReID). The first one is on by default. The Ultralytics [tracking documentation](https://docs.ultralytics.com/modes/track/) describes BoT-SORT as extending ByteTrack with camera-motion compensation and optional ReID, and says the compensation applies an affine warp, estimated each frame, to the Kalman filter states before matching. In plain words: if the whole camera shifts, every box on screen moves even though nobody in the scene moved, and the tracker predicts positions from the old image. Estimating how the background moved and correcting for it keeps the predicted boxes near the real ones.

The setting is `gmc_method` in `botsort.yaml`. The comment in that file reads "Global motion compensation: sparseOptFlow|orb|sift|ecc|none; helps moving camera scenes". The default is `sparseOptFlow`, and `none` turns it off. The docs say that for a static camera you can set `none` to save a few milliseconds per frame, and that for heavy camera motion you should keep `sparseOptFlow`. On this CPU the saving was about 11 ms at the object counts where it was steady. That is more than "a few", so measure it on your own hardware.

Appearance matching (`with_reid`) is off by default and I did not test it.

## What to do with this

- **Fixed camera on a wall or pole:** try `gmc_method: none` and check that the tracks look the same on your own footage. On this laptop that saves around 11 ms per frame, about 7 percent of a 150 ms detector step.
- **Moving camera (handheld, drone, a vehicle, a PTZ that pans):** this test cannot tell you whether you need motion compensation. That needs real footage with real camera motion and a way to score the tracks. The docs recommend it for moving cameras, and I would believe them over my speed chart. [BoT-SORT vs ByteTrack](post:botsort-vs-bytetrack) covers how to choose.
- **Crowded scenes:** budget roughly 0.1 to 0.15 ms per tracked object per frame on this class of CPU, and measure with your own detections, since real boxes overlap and may cause more matching work than my random ones.
- **If the tracker is too slow anyway:** run the detector on fewer frames and let the tracker predict in between. That trade-off is covered in [Frame Skipping and Tracking](post:frame-skipping-and-tracking).

## Limits of this test

- The motion is a random walk, not people or cars. Real objects stop, cross, occlude each other and enter and leave the frame.
- Nothing about accuracy was judged here. A cheaper tracker can still be worse on your footage.
- The simulated camera never moves, so the motion compensation had nothing to correct. It cost time and gave no visible benefit, which is exactly why this test cannot judge it fairly.
- One CPU, one library version, and other programs were running.
- The newer default tracker in recent Ultralytics versions is not tested here; see [Ultralytics Tracker Is Now the Default](post:ultralytics-tracker-new-default-8-4-231).

## Run it yourself

The script is [week_suite3_trackers.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/week_suite3_trackers.py) and the raw numbers are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_2027-01-04) (`trackers.json`). It needs `ultralytics` and `opencv-python`:

```
python week_suite3_trackers.py results_folder
```

It also runs the ID stability tests described in [Do Tracker IDs Split When Objects Move Faster?](post:tracker-id-stability-simulated-speed-test), so it takes a few minutes.

## Summary

On simulated detections, tracker cost on this laptop grew by roughly 0.1 to 0.15 ms per object. BoT-SORT with its default motion compensation added about 11 ms per frame at 5 to 100 objects, while BoT-SORT without it cost about the same as ByteTrack. Next to a 147 to 155 ms detector step that is modest, but it is not free, and whether you need the motion compensation depends on your camera, which this test cannot answer.
