---
title: "Queue Length and Wait Time Monitoring with Cameras: How It Works"
description: "How to measure queue length and wait time from camera footage: define a queue zone, count people in it, estimate wait from dwell time, and avoid the errors that make queue numbers misleading."
category: "Video Analytics"
date: 2027-01-28
tags: [queue-monitoring, wait-time, dwell-time, retail-analytics, video-analytics, tracking]
---

A queue number answers a practical question: should another counter open now? Cameras can estimate how many people are waiting and how long they have waited, without asking anyone anything. The method is simple, but a few choices decide whether the numbers are useful or misleading.

## Two numbers, two methods

**Queue length** is how many people are waiting right now. It needs detection and a zone: count the people whose position is inside the queue area.

**Wait time** is how long each person has been waiting. It needs tracking as well, because you must know that the same person was in the zone a minute ago. This is dwell time inside the queue zone. For the basics of that measurement, read [Dwell Time in Video Analytics](post:dwell-time-in-video-analytics).

You can report queue length without tracking. You cannot report a real wait time without it.

## Step 1: draw the queue zone

Draw a polygon over the floor area where people wait. Keep it to the waiting area, not the whole counter. If the zone includes the service point, people being served count as waiting. If it includes a walkway, people passing through count as queueing.

Use the point where a person stands on the floor, usually the bottom centre of the box, to decide if they are inside. The centre of the box can lie inside the zone for a person standing outside it. [Zone Intrusion and Dwell Time](post:zone-intrusion-and-dwell-time) shows the geometry.

## Step 2: count people in the zone

Run a person detector, keep the person class, and count the detections whose foot point is inside the polygon. Smooth the number over a few seconds, because the raw per-frame count jumps when a person is briefly missed.

## Step 3: estimate wait time

Track each person with a tracker such as ByteTrack, and record the time an ID enters the zone. While the ID stays in the zone, its wait is the current time minus its entry time. When the ID leaves toward the service point, store the final wait. The average of recent final waits is a better wait-time estimate than the longest current wait, which one person standing aside can distort.

If people tend to hide behind each other, the tracker may drop an ID and start a new one, which resets that person wait to zero. [Tracker ID Switches and Double Counting](post:tracker-id-switches-and-double-counting) explains why, and what to do about it. For a queue, a short grace period before an ID is considered gone helps a lot.

## Where queue monitoring goes wrong

- **Not a queue:** people standing near a display or chatting are inside the zone but not waiting. Handle this with a minimum dwell time and a zone that matches the actual line.
- **Crowding:** in a tight queue, boxes overlap and the detector merges or misses people. A camera mounted higher, looking down at an angle, reduces overlap.
- **Stale numbers:** a wait time computed only from people who have already left is always behind. Show both the current longest wait and the recent average.
- **Camera angle:** a camera at floor level along the queue sees mostly the first few people. Use a high angle across the line.

## Alerts that people will not ignore

An alert such as queue longer than N people for more than M minutes is more useful than one for every spike. Pick N and M from real data, then review how many alerts fire per day. If staff ignore them, the thresholds are too sensitive. [Reduce False Alarms in Production](post:reduce-false-alarms-in-production) covers how to tune this.

## Privacy

Queue monitoring needs counts and times, not faces. Do not store identities, and keep raw video only as long as you need it for checking. Tell people that cameras are in use, and read [Privacy and Ethics in Camera Analytics](post:privacy-and-ethics-camera-analytics) before deploying in a shop, a clinic or a public place.

## Check it against a stopwatch

Pick a few people in a recorded clip, time how long they wait by hand and compare it with the system. Do this at a quiet time and at the busiest time. Error is usually small when the line is short and grows when it is crowded, which is exactly when you need the number most. Use clips you did not tune on, as in [Why Your Test Set Flatters You](post:why-your-test-set-flatters-you).

## Try zones and dwell time on a sample clip

The free [CV Test Bench demo](https://mhmasum.dev/cv-test-bench/) shows zone rules and dwell-time alerts on sample footage in your browser. More short explanations are on the [Easiest Tech YouTube channel](https://www.youtube.com/@easiesttech6875).

## Summary

Draw a zone over the waiting area, count people in it for queue length, and track each person for wait time. Use foot points, smooth the numbers, handle ID drops with a grace period, and check the result against a stopwatch in busy conditions.
