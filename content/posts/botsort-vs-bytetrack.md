---
title: "BoT-SORT vs ByteTrack: Choosing a Tracker in Ultralytics"
description: "ByteTrack or BoT-SORT? What each tracker adds, when camera motion compensation and ReID are worth the cost, and how to switch and tune them in Ultralytics."
category: "Video Analytics"
date: 2026-11-29
updated: 2026-12-10
tags: [tracking, bytetrack, botsort, reid, yolo, video-analytics]
---

*Update, 10 December 2026: since Ultralytics 8.4.231, `model.track()` uses the new [Ultralytics Tracker](post:ultralytics-tracker-new-default-8-4-231) by default. ByteTrack and BoT-SORT are still included when you name them.*

ByteTrack and BoT-SORT are the two trackers most people meet first, because both ship with Ultralytics and both are one argument away. They are closely related. BoT-SORT is built on top of ByteTrack and adds two things: compensation for camera movement, and an optional appearance model. Whether those additions help you depends almost entirely on your camera and your scene.

This article explains the difference in plain terms, gives a way to choose, and shows the settings that matter. If tracking itself is new to you, start with [Object Tracking Explained: SORT, ByteTrack and Friends](post:object-tracking-bytetrack-explained).

## What ByteTrack does

ByteTrack (Zhang et al., "ByteTrack: Multi-Object Tracking by Associating Every Detection Box") keeps the simple SORT recipe: predict each track with a Kalman filter, then match predictions to detections by box overlap. Its one idea is about which detections to use.

Most trackers throw away low-confidence detections. ByteTrack keeps them for a second round:

1. Match tracks to high-confidence detections first.
2. Take the tracks that are still unmatched and try them against the low-confidence detections.

A person half hidden behind a shelf often still produces a box, just with a low score. The second round lets the existing track hold on to that weak box. A low-score box can keep a track alive, but it cannot start a new one, so background noise does not turn into new IDs.

There is no appearance model and nothing that looks at pixels. That is why ByteTrack is cheap.

## What BoT-SORT adds

BoT-SORT (Aharon et al., "BoT-SORT: Robust Associations Multi-Pedestrian Tracking") starts from the same two-round matching and adds:

- **Camera motion compensation.** A Kalman filter assumes objects move smoothly in the image. When the camera itself pans, shakes or flies, every box jumps at once and the predictions are all wrong together. BoT-SORT estimates how the background moved between frames and shifts the predicted boxes to match before association.
- **Optional re-identification (ReID).** An appearance model turns each detection into a feature vector. When overlap alone is ambiguous, the tracker can also ask whether the detection looks like the track.
- **A different Kalman state.** It tracks box width and height directly, which the authors found fits boxes better than the older aspect-ratio form.

![Two columns. ByteTrack: Kalman prediction, match high-score boxes, then match low-score boxes. BoT-SORT: the same three steps plus camera motion compensation before matching and an optional ReID appearance check.](img:botsort-vs-bytetrack-what-each-adds.png "BoT-SORT is ByteTrack plus two additions. Each addition costs time, so only pay for the one your footage needs.")

## How to choose

Ask two questions about your footage.

**Does the camera move?** A fixed CCTV camera on a wall does not. A handheld phone, a drone, a vehicle camera or a PTZ camera on patrol does. With a fixed camera, camera motion compensation has nothing to correct and only costs time. With a moving camera it is often the difference between stable IDs and constant switches.

**Do objects cross and look alike?** In a queue or a crowd, two people can swap places while their boxes overlap. Overlap alone cannot tell them apart afterwards. An appearance model can, if the people actually look different at your resolution. Workers in identical uniforms seen from above are a hard case for any ReID model.

| Your situation | Start with |
| --- | --- |
| Fixed camera, objects mostly apart | ByteTrack |
| Fixed camera, crowded, frequent crossings | BoT-SORT with ReID on, camera compensation off |
| Moving camera | BoT-SORT with camera compensation on |
| Moving camera and crowded | BoT-SORT with both, then measure the cost |

The Ultralytics documentation gives the same direction: ByteTrack as the lightweight baseline for static or near-static cameras, and BoT-SORT as the general-purpose choice, especially for moving cameras.

Most of my own work is on fixed cameras, and there ByteTrack with a well-tuned detector has been enough far more often than not. When counts went wrong, the cause was usually missed detections or a badly placed counting line, not the choice of tracker. See [Reducing False Alarms in Production Video Analytics](post:reduce-false-alarms-in-production) for that side of the problem.

## Switching trackers in Ultralytics

Pick the tracker with the `tracker` argument:

```python
from ultralytics import YOLO

model = YOLO("yolo11n.pt")

# ByteTrack
results = model.track("video.mp4", tracker="bytetrack.yaml")

# BoT-SORT
results = model.track("video.mp4", tracker="botsort.yaml")
```

When you feed frames one at a time from your own loop, pass `persist=True` so the tracker keeps its state between calls. Use it only for consecutive frames of the same stream, and use a separate model instance per stream, otherwise tracks from one camera leak into another.

One thing to check in your installed version: the tracker used when you pass no `tracker` argument has changed over time. From version 8.4.231 the default is Ultralytics Tracker; before that the documentation named TrackTrack. If your results changed after an upgrade, this is a likely reason. Name the tracker explicitly in production code so an upgrade cannot change it under you.

## The settings that matter

Both trackers read a YAML file. Copy the built-in one, change values, and pass your copy's path. The two files share these keys:

- `track_high_thresh`: detections at or above this score go into the first matching round.
- `track_low_thresh`: detections between this and the high threshold can only recover existing tracks. Anything below is ignored.
- `new_track_thresh`: the score needed to start a new track. Raise it if you see short-lived junk IDs.
- `track_buffer`: how many frames a lost track is kept before it is dropped. Longer survives longer occlusions but raises the risk of a wrong reconnect.
- `match_thresh`: how strict the association is.

BoT-SORT adds:

- `gmc_method`: the camera motion compensation method. The default is `sparseOptFlow`. Set it to `none` on a fixed camera to save time per frame.
- `with_reid`: off by default. Turn it on only when look-alike crossings cause ID swaps.
- `model`: the ReID model. `auto` uses features from the detector when they are available.
- `proximity_thresh` and `appearance_thresh`: the overlap needed before appearance is considered, and how similar two appearances must be to match.

Open the file in your own install before relying on any default. Names and values change between releases.

A common mistake is to tune `track_buffer` in frames and then change the frame rate. Thirty frames is one second at 30 FPS and three seconds at 10 FPS. If you analyse fewer frames per second, revisit it. See [How Many FPS Does Video Analytics Need?](post:how-many-fps-does-analytics-need).

## Measure before you decide

Do not choose from a demo video. Take a few minutes of your own footage that includes the hard moments (crossings, occlusions, the busy hour), run both trackers with the same detector, and compare:

- the number of ID switches on a hand-checked clip,
- your actual output, such as the count at a line, against a manual count,
- time per frame for the whole pipeline, measured properly ([Measuring FPS and Latency Correctly](post:measuring-fps-and-latency-correctly)).

If ByteTrack gives the right counts, stop there. If it does not, switch on one BoT-SORT addition at a time so you know which one helped and what it cost.

## Checklist

- Fixed camera: start with ByteTrack.
- Moving camera: use BoT-SORT with camera motion compensation.
- Look-alike crossings: try ReID, and check it helps at your resolution.
- Name the tracker explicitly; do not rely on the default.
- Set `gmc_method: none` on fixed cameras when using BoT-SORT.
- Re-tune `track_buffer` whenever the analysed frame rate changes.
- Compare on your own footage with counts, not by eye.

Next steps: put tracks to work in [People Counting with Line Crossing: A Practical Tutorial](post:people-counting-line-crossing) and [Zone Intrusion and Dwell Time Alerts](post:zone-intrusion-and-dwell-time).

Primary reference: [Ultralytics tracking documentation](https://docs.ultralytics.com/modes/track/).
