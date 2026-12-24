---
title: "Dwell Time in Video Analytics: How to Measure It Correctly"
description: "How to measure dwell time from tracked detections: define a visit, handle gaps and ID switches, and report medians and percentiles instead of one average."
category: "Video Analytics"
date: 2026-12-02
updated: 2026-12-08
tags: [dwell-time, tracking, retail-analytics, metrics, video-analytics]
---

Dwell time is how long a person or object stays in an area. Shops use it to see how long customers stand at a display, sites use it to spot loitering, and queue systems use it to estimate waiting. It sounds like a single subtraction, exit time minus entry time, and the first version of it usually looks right on a demo clip. The same measurement underlies [queue length and wait time monitoring](post:queue-length-and-wait-time-monitoring-with-cameras).

<figure style="max-width:315px;margin:1.5rem auto;text-align:center"><iframe width="315" height="560" src="https://www.youtube-nocookie.com/embed/z4jRcYavfXs" title="Watch: a dwell-time alert in 20 seconds" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border:0;max-width:100%"></iframe><figcaption>Watch: a dwell-time alert in 20 seconds. <a href="https://www.youtube.com/@easiesttech6875">More on YouTube</a></figcaption></figure>

On real footage the number is much less stable than it looks. This article covers how to define a visit, which errors move the number most, and how to report it so a decision can rest on it. For the zone and alert mechanics, see [Zone Intrusion and Dwell Time Alerts](post:zone-intrusion-and-dwell-time). This post is about the measurement itself.

## Define a visit first

Before writing code, write down what counts as one visit:

- **Where does it start and end?** Inside a polygon, or inside it for a minimum time? Use a fixed test point such as the bottom centre of the box, so the rule is the same for every track.
- **How short is too short?** A person walking across the corner of a zone is not dwelling. Set a minimum duration below which a visit is not counted.
- **How long can a track disappear before the visit ends?** This is the grace period, and it is the setting that changes the number most.

Put these three values in the configuration and record them next to every result. A dwell figure without them cannot be compared with any other.

## The three errors that move the number

### 1. Gaps in the track

People walk behind shelves, other people and pillars. The tracker loses them for a few seconds and then finds them again. If your code ends the visit the moment a track disappears, one long visit becomes two short ones, and the average falls.

A grace period fixes most of this: when a track disappears, keep the visit open for a set number of seconds, and close it only if the track does not come back.

![One 50-second visit split into two by a short gap, and merged again with a grace period](img:dwell-time-in-video-analytics-grace-period.png)

Choose the grace period from your footage, not from a guess. Too short and visits split. Too long and two different people who pass through the same spot get merged.

### 2. ID switches

When the tracker gives the same person a new ID, the new ID looks like a new visit that starts in the middle of the zone. One long visit again becomes two short ones. This is covered in [Tracker ID Switches and Double Counting](post:tracker-id-switches-and-double-counting). A cheap safeguard is to treat a track that starts inside the zone, far from any entrance, as a continuation of a recent track that ended nearby, rather than a new arrival. If the person moves between cameras, see [following a person across cameras](post:multi-camera-handover-and-reid).

### 3. Sampling and frame rate

If you run detection on every fifth frame, the entry and exit times are only known to within that interval. For a dwell of several minutes this is negligible. For a dwell of a few seconds it is a large share of the answer. Always compute time from the video timestamp, not by counting frames, so dropped frames do not stretch the clock.

## A small implementation

```python
class DwellTracker:
    def __init__(self, grace_s=5.0, min_visit_s=2.0):
        self.grace_s = grace_s
        self.min_visit_s = min_visit_s
        self.open = {}      # track id -> [start, last_seen]
        self.finished = []  # completed visit durations in seconds

    def update(self, inside_ids, now):
        for tid in inside_ids:
            if tid in self.open:
                self.open[tid][1] = now
            else:
                self.open[tid] = [now, now]
        for tid in list(self.open):
            start, last_seen = self.open[tid]
            if tid not in inside_ids and now - last_seen > self.grace_s:
                duration = last_seen - start
                if duration >= self.min_visit_s:
                    self.finished.append(duration)
                del self.open[tid]
```

Call `update` once per processed frame with the set of track IDs whose test point is inside the zone, and `now` taken from the video timestamp. When the stream ends, close the open visits the same way so the last people are not lost.

## Report it as a distribution

Dwell times are skewed: most visits are short and a few are very long. One person who sits in the zone all day pulls the average up and says nothing about the typical visit. Report these instead:

- The **median** visit length, which is what a typical visit looks like.
- A **high percentile** such as the 90th, which shows how long the long visits are.
- The **count of visits**, so a reader knows how much data stands behind the figure.

Plot a histogram at least once. A histogram with two humps tells you something an average hides, for example people who glance at a display and people who stop to read it.

## Check it against ground truth

Pick ten minutes of footage, watch it, and write down by hand the entry and exit time of each visitor. Compare with the system's output. Count the visits it split, merged or missed, then adjust the grace period and re-run. This is the same idea as building a [replay set](post:building-a-replay-set): a fixed clip you can re-run after every change, so you know whether the number moved because the world changed or because your code did.

## Checklist

- [ ] Visit definition written down: test point, minimum duration, grace period
- [ ] Time taken from video timestamps, not frame counts
- [ ] Grace period chosen from real footage
- [ ] ID switches inside the zone handled or at least measured
- [ ] Median, percentile and visit count reported, not just the mean
- [ ] Ten minutes checked by hand against the system's output

## Next steps

Decide what the numbers should trigger, and when: [Designing Alert Rules: Schedules, Cooldowns and Escalation](post:designing-alert-rules).

Primary reference: [Roboflow Supervision time in zone example](https://github.com/roboflow/supervision/tree/develop/examples/time_in_zone).
