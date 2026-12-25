---
title: "How to Count Vehicles with YOLO and OpenCV: Traffic Basics"
description: "Count vehicles with YOLO and OpenCV: pick the classes, track each vehicle, count by lane and direction, and avoid the camera and tracking mistakes that skew counts."
category: "Video Analytics"
date: 2027-01-12
updated: 2026-12-25
tags: [vehicle-counting, traffic-counting, yolo, opencv, tracking, video-analytics]
---

Vehicle counting looks like people counting with bigger objects, and the core idea is the same: detect, track, then count each tracked object once when it crosses a line. The differences are speed, direction and how the camera is mounted. Those three decide whether your counts are usable.

If you have not built a counter before, start with [People Counting with Line Crossing](post:people-counting-line-crossing). This article assumes that idea and covers what changes for roads.

## Decide what you are counting

Pretrained COCO detectors know car, bus, truck and motorcycle. Bicycle and person are also there. Before you write code, decide which classes you count and how you want them reported:

- **Total vehicles** is the simplest. Merge car, bus, truck and motorcycle into one count.
- **By class** is more useful for planning. A bus and a motorcycle load a road very differently.
- **By direction** needs a tracker and a line, plus a clear rule for which side is which direction.

Small or unusual vehicles such as auto-rickshaws, tuk-tuks or carts may not map cleanly to a COCO class. Check what your model calls them on your own footage before trusting the totals.

## Camera placement matters more than the model

A camera that looks along the road from above and slightly ahead of traffic sees each vehicle as a separate object for longer. A camera at the side of the road, close to the kerb, sees vehicles overlap constantly. Two vehicles that overlap look like one box, and one vehicle that is hidden behind another loses its track.

A few rules that help:

- Mount high enough to see over the top of the nearest vehicle.
- Point it so vehicles move toward or away from the camera, not straight across a narrow view.
- Keep the counting line where vehicles are fully visible and not yet crowded together, such as before a junction.

[How Many Pixels on Target](post:how-many-pixels-on-target-camera-distance-and-lens) explains how to check that a vehicle is large enough in the frame for the detector to see it reliably, especially at night or at distance.

## Track, then count once

A detector sees each frame alone, so a vehicle that moves through the scene is a different detection every frame. A tracker such as ByteTrack links them into one ID, and you count when that ID crosses the line. See [Object Tracking with ByteTrack, Explained](post:object-tracking-bytetrack-explained) for how that linking works.

Fast vehicles make tracking harder in one specific way: they move a long way between frames, so the box in frame 10 barely overlaps the box in frame 9. If your frame rate is low, the tracker may start a new ID. That is a double count. Raising the processing frame rate, or lowering the load some other way, is often a bigger fix than changing the model. [Tracker ID Switches and Double Counting](post:tracker-id-switches-and-double-counting) covers the failure and the fixes in more detail.

## Count by lane and direction

For each lane, draw its own counting line or zone, and give it a name. When a tracked vehicle crosses a line, record the lane, the direction, the vehicle class and a timestamp. Direction comes from comparing the vehicle position before and after it crosses: if it moves from the A side to the B side, that is one direction, and the reverse is the other.

Two details avoid trouble:

- Use a point on the vehicle that crosses the line cleanly, such as the bottom centre of the box, rather than the centre of a tall truck box.
- Remember each ID that has already been counted so a vehicle that stops on the line is not counted again.

## Night, rain and glare

Headlights, wet roads and lens glare create the worst cases. A headlight can look like a separate object, and wet reflections can produce ghost boxes. Check your counter on night and rain clips before you rely on it, not only on a sunny clip. [Reduce False Alarms in Production](post:reduce-false-alarms-in-production) lists practical ways to cut ghost detections.

## What the pretrained model scores on vehicle classes

These are per-class AP values for YOLO11s on all 5,000 COCO val2017 images at three input sizes. AP is the COCO average over IoU 0.5 to 0.95.

| Class | Input 320 | Input 640 | Input 1280 |
|---|---|---|---|
| Car | 0.308 | 0.449 | 0.503 |
| Motorcycle | 0.414 | 0.505 | 0.423 |
| Bus | 0.613 | 0.711 | 0.523 |
| Truck | 0.262 | 0.355 | 0.318 |

Truck is the weakest of the four at 320 and 640, so merge the vehicle classes for a total and be careful with a truck count on its own. Going to 1280 helped cars a little and hurt the other three, so bigger is not always better. These are everyday photographs rather than road cameras, and AP measures detection, not counting. The raw JSON files are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc).

## Check the count against a hand count

A counting system is a measurement, so test it like one. Record a clip, count the vehicles by hand and compare. Repeat in the worst conditions you expect: rush hour, night, rain. Use a held-out clip that you did not tune on, as explained in [Why Your Test Set Flatters You](post:why-your-test-set-flatters-you). Report the error as a percentage of the hand count, for each condition.

## Privacy and legal limits

Traffic counting does not need to read plates or identify people. Keep only the counts when you can. If the camera is on public land or a shared road, check what local rules say before you deploy. [Privacy and Ethics in Camera Analytics](post:privacy-and-ethics-camera-analytics) covers the basics.

## Try detection and tracking on a sample clip

The free [CV Test Bench demo](https://mhmasum.dev/cv-test-bench/) lets you see detection, tracking and counting behaviour in your browser. More short explanations are on the [Easiest Tech YouTube channel](https://www.youtube.com/@easiesttech6875).

## Summary

Pick the vehicle classes you care about, mount the camera so vehicles do not hide each other, track each vehicle, and count it once per lane and direction. Then check the result against a hand count in bad conditions. Most traffic counting errors come from camera placement and tracking, not from the detector.
