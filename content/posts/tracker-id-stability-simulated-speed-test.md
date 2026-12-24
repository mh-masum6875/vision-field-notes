---
title: "Do Tracker IDs Split When Objects Move Faster? A Simulated Test of ByteTrack and BoT-SORT"
description: "A simulated stress test of track ID splitting: ByteTrack and BoT-SORT kept IDs perfect at three speeds and split about 15 percent at the fastest. What that means for counts."
category: "Video Analytics"
date: 2027-01-12
tags: [tracking, bytetrack, botsort, counting, id-switch, benchmark, simulation]
---

If you count people by counting unique track IDs, a tracker that gives one person two IDs makes your count run high. So a fair question is: how fast can objects move before a tracker starts splitting identities? I tried to answer it with a small simulation of ByteTrack and BoT-SORT.

This is a simulated stress test. It is not real footage, there is no detector, and it cannot tell you which tracker is better on real scenes. I will say why in more detail below.

## What I measured

- **Machine and software:** AMD Ryzen 5 4600H laptop, Windows 11, Ultralytics 8.4.214 with its `BYTETracker` and `BOTSORT` classes, default settings from the shipped yaml files. BoT-SORT ran with `gmc_method: none` here.
- **The simulation:** 20 objects move as a random walk across a 1280 x 720 frame for 300 frames. Each object starts with a random velocity (a Gaussian with a standard deviation I call `vstd`, in pixels per frame), the velocity decays by a factor of 0.98 each frame with a little random push added, and objects bounce off the edges. Each frame every object is detected with probability 0.9, so 10 percent of detections drop out. Box positions and sizes get small Gaussian jitter.
- **No false boxes in this test:** I removed the 2 extra false boxes per frame that the speed test used elsewhere, so only the motion and the dropouts can cause a split.
- **The metric:** the number of distinct track IDs the tracker ever reported (ignoring the first 10 frames) divided by the number of true objects. 1.0 is perfect. 1.15 with 20 objects means 23 distinct IDs, so three extra.
- **Four speeds:** `vstd` of 1.5 (the setting used in the speed benchmark), 4, 8 and 12 pixels per frame.
- **Not repeated:** each point is one run with a fixed random seed, so there is no error bar. A different seed could give a slightly different ratio.

## Results

![Bar chart of the ratio of distinct track IDs to true objects for 20 simulated objects. ByteTrack and BoT-SORT with gmc none both score 1.00 at velocity standard deviations of 1.5, 4 and 8 pixels per frame and 1.15 at 12.](img:tracker-id-stability-simulated-speed-test.png "Distinct IDs divided by true objects, 20 simulated objects, no false boxes. Both trackers gave identical values. The axis starts at 0.9. Simulated motion, one run per bar.")

| Initial speed spread (px/frame) | ByteTrack | BoT-SORT (gmc none) |
|---|---|---|
| 1.5 | 1.00 | 1.00 |
| 4 | 1.00 | 1.00 |
| 8 | 1.00 | 1.00 |
| 12 | 1.15 | 1.15 |

## What it shows

**IDs were perfect in every gentler setting.** At 1.5, 4 and 8 pixels per frame, both trackers kept exactly one ID per object even with 10 percent of detections missing at random. A missing detection for a frame or two is easy for these trackers, because the Kalman filter predicts where the box should be and the track survives the gap.

**At the fastest setting both trackers split about 15 percent.** At `vstd` 12, the ratio was 1.15 for both, so 3 extra IDs among 20 objects. With objects that move this fast, a box can jump far enough between frames that it no longer overlaps its predicted position, and when a dropout happens on top of that, the tracker starts a new track. (I have not looked inside the tracker to confirm this exact path; it is my reading of the result.)

**The two trackers gave identical numbers, and I would not read that as a tie.** In this simulation the camera never moves and the boxes carry no appearance information. The things BoT-SORT adds over ByteTrack, camera-motion compensation and optional appearance matching, were switched off (motion compensation) or never on (appearance matching) and would have had nothing to work with anyway. Identical results are what I should expect. This test cannot rank the two trackers on real footage.

**With false boxes the ratio stayed near 1.0 as well.** In the speed benchmark in [ByteTrack vs BoT-SORT: Tracker Speed by Number of Objects](post:bytetrack-vs-botsort-speed-by-object-count), which uses the gentlest motion plus 2 false boxes per frame, the ratio was 1.00 at 5, 20 and 50 objects and between 1.01 and 1.03 at 100 and 200 objects, for all three tracker setups. That is a handful of extra IDs in a crowded simulated scene.

## Why the ratio matters for counting

If you count by unique IDs, as in [counting people with YOLO and OpenCV](post:count-people-with-yolo-and-opencv-beginner-guide), every split adds one to the count. A ratio of 1.15 means the count runs about 15 percent high in that scene. If you count line crossings instead, as in [people counting with line crossing](post:people-counting-line-crossing), a split can still double count if both IDs end up crossing the line. [Tracker ID Switches and Double Counting](post:tracker-id-switches-and-double-counting) goes through the cases and the counting rules that tolerate them.

Note that this ratio only measures splitting. A tracker can also merge two people into one ID or swap IDs between two people, and neither shows up as a ratio above 1.0. This test does not measure those errors.

## An honest note about the simulator

An earlier version of my simulator used faster, noisier motion and gave much higher ratios. I changed it because I could not defend those motion settings as a stand-in for any real scene, and the splitting it produced said more about my settings than about the trackers. That is why the motion settings are written out in the script's docstring and in this post. If you change them, the ratio will change, sometimes a lot. A simulation like this is a stress test with knobs, and the numbers depend on where the knobs are. I am not quoting the earlier numbers.

## What to do with this

- **Do not copy the 1.15.** It belongs to this made-up motion, at one speed setting, with 20 objects. Real footage will give a different number, higher or lower.
- **Do measure the ratio on your own footage.** Take a short clip where you know the true number of people, run the tracker, and compare the number of unique IDs to the truth. That is the number that matters for your counts. [Evaluating Video Analytics by Events](post:evaluate-video-analytics-by-events) describes a way to do this.
- **Remember that speed in pixels per frame depends on frame rate.** If you skip frames to save compute, objects move further between the frames the tracker sees, which makes the fast case in this test more relevant. See [Frame Skipping and Tracking](post:frame-skipping-and-tracking).
- **Choose between trackers on real footage.** [BoT-SORT vs ByteTrack](post:botsort-vs-bytetrack) covers the trade-offs. This post gives you no reason to prefer either.

## Limits of this test

- Simulated detections, no detector, no real video.
- A static simulated camera, so motion compensation was not exercised. No appearance cues, so ReID was not exercised.
- Twenty objects, one random seed per point, no error bars.
- Only ID splitting is measured. Accuracy, merges and swaps are not.
- The computer was running other programs, but this experiment counts IDs and does not depend on timing.

## Run it yourself

The script is [week_suite3_trackers.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/week_suite3_trackers.py), and the raw numbers (`speed_stress_id_ratio_20_objects` and `no_false_boxes_id_ratio` inside `trackers.json`) are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_2027-01-04). The simulator is the `frames()` function; its `vstd`, `dropout` and `n_false` arguments are the knobs.

```
python week_suite3_trackers.py results_folder
```

## Summary

In a simulation with 20 objects and 10 percent random dropouts, ByteTrack and BoT-SORT both kept one ID per object at initial speed spreads of 1.5, 4 and 8 pixels per frame, and both split to a ratio of 1.15 at 12. They gave identical numbers because the simulation has no camera motion and no appearance cues, so it cannot rank them. The useful takeaway is the method: count distinct IDs against a known true number on your own footage, because an inflated unique-ID count makes people counts run high.
