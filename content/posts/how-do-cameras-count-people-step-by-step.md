---
title: "How Do Cameras Count People? A Simple Step-by-Step Explanation"
description: "How do cameras count people without storing faces? A friendly step-by-step explanation of detection, tracking and counting lines, with the common mistakes to avoid."
category: "Video Analytics"
date: 2027-02-01
tags: [people-counting, video-analytics, beginners, explained, tracking]
---

Ever wondered how a shop knows exactly how many people came in today? There is no person with a clicker. A camera and a small program do it, and the idea is simpler than it sounds.

## The idea in one sentence

Find every person in each frame, follow each one, and add one to the count when someone crosses an invisible line.

## Step 1: Find the people

Video is just many photos per second. For each one, a detector looks for people and draws a box around each. A popular detector is YOLO, explained in [What Is YOLO?](post:what-is-yolo).

At this point the computer knows where people are, but not who is who.

## Step 2: Follow each person

If you only counted boxes each frame, one person standing still for a minute would be counted sixty times. So a tracker gives each person a number and keeps it as they move. Person 7 stays person 7. [ByteTrack explained](post:object-tracking-bytetrack-explained) shows how it matches boxes between frames.

## Step 3: Draw an invisible line

Pick a line across the door. When a tracked person's feet go from one side to the other, that is one count, and the direction tells you in or out. Use the feet, not the middle of the box, because the box centre can cross the line while the person has not. [Counting People With a Line Crossing](post:people-counting-line-crossing) goes into the details.

## Step 4: Turn counts into something useful

Store only the number and the time, for example "14:05, in, 1". From that you get busiest hours, daily totals and staffing ideas. No faces are needed, and nothing needs to be saved about who someone is. See [Privacy and Ethics in Camera Analytics](post:privacy-and-ethics-camera-analytics).

## Why counts go wrong

- **ID switches:** the tracker loses someone and gives them a new number, so they get counted twice. [Tracker ID Switches and Double Counting](post:tracker-id-switches-and-double-counting) covers the fix.
- **Crowds:** people overlap and boxes merge.
- **Bad angle:** a camera at floor level misses people behind others. A high angle works better.
- **No check:** nobody compared the result with a hand count.

The best habit is the cheapest: count a short clip by hand, then compare. If the numbers are close, you can trust it.

## See it working

Try the [CV Test Bench demo](https://mhmasum.dev/cv-test-bench/) in your browser to watch detection, tracking and counting on sample footage. If you want to build it yourself, follow [Count People With YOLO and OpenCV](post:count-people-with-yolo-and-opencv-beginner-guide). Short videos on this are on the [Easiest Tech YouTube channel](https://www.youtube.com/@easiesttech6875).

## The short version

Detect people, track them with an ID, count when the ID crosses a line, and store only the numbers. Check against a hand count and your system will be better than most.
