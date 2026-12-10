---
title: "Ultralytics Tracker Is Now the Default in model.track()"
description: "Ultralytics 8.4.231 makes the new Ultralytics Tracker the default. What changed, the vendor benchmarks, and how to keep ByteTrack or BoT-SORT."
category: "Video Analytics"
date: 2026-12-10
tags: [ultralytics, tracking, bytetrack, botsort, reid, yolo]
---

Since Ultralytics 8.4.231, released on 8 December 2026, `model.track()` uses a new tracker called Ultralytics Tracker unless you name another one. The company's tracking solutions, such as object counting, default to it too. If you upgrade and your code never set the `tracker` argument, your track IDs and counts can change. The previous default was TrackTrack, so pass `tracker="tracktrack.yaml"` if you want the old behaviour back.

*Last checked 10 December 2026.*

## What changed

The [8.4.231 release notes](https://github.com/ultralytics/ultralytics/releases/tag/v8.4.231) list the new tracker as the main feature. According to those notes, Ultralytics' [announcement post](https://www.ultralytics.com/blog/bytetrack-vs-botsort-ultralytics-tracker) and the [tracking documentation](https://docs.ultralytics.com/modes/track/):

- It is still tracking by detection. A Kalman filter predicts motion, and optical flow compensates for camera movement.
- It also compares appearance. The features come from the YOLO detector you are already running, so there is no separate re-identification (ReID) model to download.
- A new object gets an ID only after repeated observations confirm it.
- A lost track is remembered for a number of seconds, not a number of frames. The default is 10 seconds.
- It works with detect, segment, pose and oriented box (OBB) models.

The appearance matching needs a compatible PyTorch YOLO model. On backends that do not expose those features, the tracker falls back to motion only. The documentation does not list which exported formats fall on which side, so if you deploy with ONNX, TensorRT or OpenVINO, check this before expecting the same results as on your laptop.

## The settings file

The new file is `ultralytics-tracker.yaml`, and it is much shorter than the older ones. These are the values in the 8.4.231 source:

| Setting | Default | What it controls |
| --- | --- | --- |
| `with_reid` | `True` | Use appearance features from the detector |
| `track_low_thresh` | 0.1 | Lowest score that can be matched to a track |
| `new_track_thresh` | 0.55 | Starting confidence for a new track |
| `max_age` | 10.0 | Seconds an unseen identity is kept |

Note `max_age`. If you are used to `track_buffer: 30`, that is one second of 30 FPS video. Ten seconds is a much longer memory. That may help with long occlusions, but in a busy doorway it is worth checking that a new person is not picking up an old ID.

Because the limit is in seconds, the tracker needs to know the timing of your video. Ultralytics says it reads the video's frame rate and assumes 30 FPS when there is no timing information. If you feed frames from your own loop or a live stream, test how long lost tracks really survive.

## How to keep or switch your tracker

```python
from ultralytics import YOLO

model = YOLO("yolo26n.pt")

# New default
model.track("video.mp4", tracker="ultralytics-tracker.yaml")

# Previous options, still included
model.track("video.mp4", tracker="bytetrack.yaml")
model.track("video.mp4", tracker="botsort.yaml")
```

On the command line:

```bash
yolo track model=yolo26n.pt source="video.mp4" tracker="bytetrack.yaml"
```

`ocsort.yaml`, `deepocsort.yaml`, `fasttrack.yaml` and `tracktrack.yaml` are also still there. In 8.4.230 the default was `tracktrack.yaml`. For how the two best known options differ, see [BoT-SORT vs ByteTrack](post:botsort-vs-bytetrack).

If you only want motion tracking from the new one, copy the YAML, set `with_reid: False`, and pass the path to your copy.

## What the benchmarks say

These numbers are Ultralytics' own. I have not reproduced them. All trackers used the same YOLO26x detector at image size 1280, and scores are IDF1 (higher means identities are kept better):

| Dataset | Ultralytics Tracker | BoT-SORT | ByteTrack |
| --- | --- | --- | --- |
| MOT17 | 60.13 | 57.47 | 54.92 |
| MOT20 (crowds) | 47.55 | 38.85 | 37.28 |
| DanceTrack | 55.24 | 44.35 | 41.15 |
| KITTI pedestrians | 69.83 | 63.20 | 63.58 |

On MOT17 the company reports 247 ID switches against 498 for BoT-SORT.

Read these with three limits in mind. They are measured on training splits with an off-the-shelf detector, so they are not comparable with public leaderboards. The other trackers ran with appearance matching off and a 30 frame buffer, while the new one kept tracks for 10 seconds. And the new tracker also used some lower-confidence detections than the others, which the company says accounts for part of the gain.

On speed, Ultralytics reports it as close to ByteTrack and faster than BoT-SORT: about 14.8 ms per frame on MOT17 against 14.8 ms for ByteTrack and 19.8 ms for BoT-SORT. That is the whole `model.track()` call on a high-end server GPU (RTX PRO 6000 Blackwell). It tells you nothing about a Jetson or a Raspberry Pi.

## What to do now

1. Check which version you run with `pip show ultralytics`.
2. If you have a system in production, pin the version, or set `tracker` explicitly. Preferably both.
3. Before switching, run old and new on the same recorded footage and compare your real output, such as a line count against a manual count. A small [replay set](post:building-a-replay-set) makes this quick.
4. Look at the first seconds of each track. Because an ID waits for confirmation, objects that cross your frame very quickly are worth checking.
5. If counts get worse, see [Tracker ID Switches and Double Counting](post:tracker-id-switches-and-double-counting) before blaming the tracker. Missed detections are often the real cause.

The same release also changes a few other things, including refreshed splits for six datasets. If you compare training results across versions, read the notes first. This follows [another default change in 8.4.228](post:ultralytics-max-det-1000-retina-masks-default-change), so an upgrade from an older version can move more than one thing at once.

## What is still unclear

- Which exported model formats get appearance matching.
- How it behaves on small edge hardware.
- Whether independent tests will match the vendor's scores. I found none yet.

The licence has not become simpler: Ultralytics code is offered under AGPL-3.0 or a paid Enterprise licence. See [YOLO Licenses Explained](post:yolo-licenses-explained) before putting it in a closed product.
