---
title: "Zone Intrusion and Dwell Time Alerts in Video Analytics"
description: "How to build zone intrusion and dwell time alerts: define polygon zones, test points with point-in-polygon, run dwell timers, and handle the edge cases."
category: "Video Analytics"
date: 2026-10-24
updated: 2026-12-08
tags: [zones, dwell-time, intrusion-detection, opencv, alerts]
---

Zone rules are the workhorse of video analytics. "Alert if a person enters this area." "Alert if a vehicle stays here longer than ten minutes." "Alert if nobody is at the station." In workplace safety, traffic, retail and waste management, many requirements reduce to these ideas: an object, a region, and sometimes a time. The geometry is easy. The reliability comes from handling the details. When a box is not enough to describe the behaviour, see [pose estimation for behaviour](post:pose-estimation-for-behaviour).

<figure style="max-width:315px;margin:1.5rem auto;text-align:center"><iframe width="315" height="560" src="https://www.youtube-nocookie.com/embed/PVHRGIYk79w" title="Watch: a zone alert fires when someone steps inside" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border:0;max-width:100%"></iframe><figcaption>Watch: a zone alert fires when someone steps inside. <a href="https://www.youtube.com/@easiesttech6875">More on YouTube</a></figcaption></figure>

<figure style="max-width:640px;margin:1.5rem auto;text-align:center"><iframe width="640" height="360" src="https://www.youtube-nocookie.com/embed/FpyzaFIwflU" title="Reduce false alarms in camera analytics: dwell time, zones and privacy explained" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border:0;max-width:100%;aspect-ratio:16/9;height:auto"></iframe><figcaption>Video: zones, dwell time and false alarms explained. <a href="https://www.youtube.com/watch?v=FpyzaFIwflU">Watch on YouTube</a>.</figcaption></figure>

## Define zones as polygons

A zone is a polygon in image coordinates: a list of points in order around the area. Draw zones on a real frame from the actual camera, not on a guess. Store them in a config file together with the image size they were drawn at, because if the stream resolution changes your coordinates are wrong unless you scale them. Storing normalised coordinates (0 to 1 of width and height) avoids this problem.

Name each zone and give it a type: intrusion, dwell, or exclusion (an area to ignore, such as a TV screen or a public road behind a fence).

## Point-in-polygon

To decide if an object is inside a zone, you test one point of its box against the polygon. OpenCV has a function for this:

```python
import cv2
import numpy as np

zone = np.array([[100, 400], [600, 400], [650, 700], [80, 700]], dtype=np.int32)

def inside(zone, point):
    # measureDist=False returns +1 inside, -1 outside, 0 on the edge
    return cv2.pointPolygonTest(zone, (float(point[0]), float(point[1])), False) >= 0
```

`cv2.pointPolygonTest` takes the contour, the point as a tuple of floats, and a flag for whether to return a signed distance. With `False`, the result is positive inside, negative outside, and zero on the edge.

## Choosing the test point

Which point of the bounding box you test changes behaviour a lot.

| Point | Good for | Weakness |
|---|---|---|
| Bottom centre (feet) | People and vehicles on a floor or ground plane | Misleading if the box is cut off at the image bottom |
| Box centre | Overhead cameras, items without a clear ground contact | For tall objects the centre is far above the feet, so it can be inside when the feet are outside, or the other way round |
| Any overlap with the zone | Strict safety areas where touching is enough | More false triggers from boxes grazing the edge |
| Fraction of box area inside | Large objects, partial entry | Needs a threshold and more computation |

For a floor-marked danger area, the bottom centre matches what people mean by "standing in the area". For a hanging machine arm or an overhead hazard, any overlap may be more appropriate. Choose by asking what the safety or business rule actually states.

![Two warehouse frames with an orange zone drawn over red floor markings. Left: a worker whose bottom-centre point is inside the zone while the box centre, at chest height, is outside. Right: the worker's whole walk as dots, blue inside the zone, white outside, grey where the box is cut off by the image edge, with an entry event and an exit event marked.](img:zone-intrusion-and-dwell-time-test-point.jpg "The test point decides the answer: here the feet are in the zone while the box centre is not. Entry and exit events are raised on confirmed transitions, and points from boxes cut off by the image edge are ignored. Footage: Intel IoT DevKit sample videos (CC BY 4.0). Detections: YOLOv8n.")

## Intrusion alerts: entry events, not states

An intrusion alert should fire on the transition from outside to inside, not on every frame that someone is inside. Keep per-track state: was the track inside last frame? If not, and it is inside now, that is an entry event. You can also generate an exit event on the opposite change.

This needs stable IDs. See [Object Tracking Explained: SORT, ByteTrack and Friends](post:object-tracking-bytetrack-explained). Without tracking, you can still raise a state-based alert ("at least one person in zone for N consecutive frames"), but you cannot tell a new arrival from someone who has been there for an hour. The same zone and tracking ideas are used to measure queues; see [queue length and wait time monitoring](post:queue-length-and-wait-time-monitoring-with-cameras).

Add a short confirmation requirement. Instead of alerting on the first frame inside, require the object to be inside for a number of consecutive frames or a short duration. This removes alerts from one-frame false detections and boxes that briefly clip a corner.

## Dwell time

For how to measure dwell time over many visits, handle gaps in a track and report it as a distribution, see [Dwell Time in Video Analytics](post:dwell-time-in-video-analytics).

Dwell alerts answer "how long has this object been in the zone?". The implementation is a dictionary of timers:

```python
import time

entered_at = {}   # track id -> monotonic time of entry

def update_dwell(tid, is_inside, now=None):
    now = now if now is not None else time.monotonic()
    if is_inside:
        entered_at.setdefault(tid, now)
        return now - entered_at[tid]
    entered_at.pop(tid, None)
    return 0.0
```

This short version never removes a track that simply disappears, and a reused ID would inherit the old time. Also store when each ID was last seen, and delete its timer after a few seconds without it.

When the returned duration exceeds the limit, raise the alert once, then suppress repeats for that track (see [Designing Alert Rules: Schedules, Cooldowns and Escalation](post:designing-alert-rules)).

Use video timestamps or a monotonic clock for durations, not frame counts, unless your frame rate is fixed and known. If frames are dropped under load, a frame count shows less time than really passed, so alerts come late. Using wall time, however, has its own problem when you process recorded files faster than real time. For file testing, derive time from the frame index and the video's frame rate.

## Edge cases that cause most bugs

**Track loss inside the zone.** If a person is hidden for a moment or the tracker drops the ID and creates a new one, the timer restarts and the dwell alert is delayed or missed. Add a grace period: do not delete a timer the moment the track disappears. Keep it for some seconds, and if a new track appears near the same spot, consider merging. This is a heuristic, so test it on real footage.

**Flicker at the boundary.** A person standing near the edge of a zone toggles between inside and outside as the box jitters. This resets the dwell timer and generates repeated entry events. Use hysteresis: require being clearly outside (for example, outside for a number of frames, or beyond a margin from the edge) before treating it as an exit.

![Line chart of measured dwell time over two minutes. The naive timer saws up and down, never above 13 seconds, because brief outside frames reset it. The timer with a 2 second grace period rises steadily and crosses the 60 second limit, where an alert fires.](img:zone-intrusion-and-dwell-time-dwell-flicker.png "A person standing near the edge for 100 seconds never triggers the naive dwell alert, because each flicker restarts the timer. A short grace period lets the timer reach the limit. Illustrative simulation.")

**Stationary non-targets.** Parked vehicles, a mannequin, a coat on a chair, or a poster of a person can be detected continuously and trigger dwell alerts. Handle them with exclusion zones, class filters, and, where appropriate, ignoring detections whose box has not moved in a very long time if that fits the rule.

**Stream gaps.** If the camera drops and reconnects, timers should not keep running through the outage, and a person who was in the zone should not be counted as dwelling during the gap. Reset or pause state on reconnect. See [Handling RTSP Dropouts: Reconnects and Health Checks](post:handling-rtsp-dropouts-and-reconnects).

**Perspective.** A zone drawn on the image maps to a ground area that depends on camera angle. Objects far from the camera are small, and zone edges near the horizon cover a large real-world distance per pixel. Draw zones with this in mind and do not expect equal sensitivity everywhere.

**Overlapping zones.** One object can be in several zones. Decide whether rules are independent or whether one zone takes priority.

**Schedules.** A rule that applies only outside working hours should compare against local time, including time zone and daylight saving changes. Keep schedule logic out of the geometry code.

## Testing zone rules

Make a test set of short clips: someone walking through the zone, standing at the edge, standing in the middle for a long time, two people overlapping, someone passing behind a pillar, and an empty scene at night. Define the expected events for each and run them as automated tests whenever you change the config or the tracker. Rule bugs are easy to introduce and hard to notice by eye.

Also review real alerts for a while after deployment. Many of the false alarms in a new zone rule come from conditions you did not think of, such as reflections, shadows or animals. For approaches to handle them, see [Reducing False Alarms in Production Video Analytics](post:reduce-false-alarms-in-production).

## Checklist

- Draw zones on real frames; store normalised coordinates.
- Pick the test point that matches the written rule.
- Alert on transitions, with a short confirmation period.
- Use time, not frame counts, for dwell, and a monotonic clock.
- Add hysteresis at the boundary and a grace period for lost tracks.
- Reset state when the stream drops.
- Test with scripted clips and review real alerts after launch.

Next steps: shape how these events reach people with [Designing Alert Rules: Schedules, Cooldowns and Escalation](post:designing-alert-rules), and see [People Counting with Line Crossing: A Practical Tutorial](post:people-counting-line-crossing) for flow-based rules.
