---
title: "How to Count People with YOLO and OpenCV (Beginner Guide)"
description: "Count people with YOLO and OpenCV: detect, track, draw a counting line, show the count on the video, and avoid the mistakes that make counts drift."
category: "Video Analytics"
date: 2026-12-05
updated: 2026-12-25
tags: [people-counting, yolo, opencv, tracking, beginner, video-analytics]
---

<figure style="max-width:640px;margin:1.5rem auto;text-align:center"><iframe width="640" height="360" src="https://www.youtube-nocookie.com/embed/hE_aXAX1y9k" title="CV Test Bench demo: people counting, dwell time, zone alerts and bottle counting" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border:0;max-width:100%;aspect-ratio:16/9;height:auto"></iframe><figcaption>Video: free CV Test Bench demo with people counting, dwell time and zone alerts on AI-generated sample footage. <a href="https://www.youtube.com/watch?v=hE_aXAX1y9k">Watch on YouTube</a>.</figcaption></figure>

People counting is the first video analytics project most people try, and it is a good one. It touches every important idea: detection, tracking, geometry and the gap between a demo that looks right and a count you can trust. This guide walks through the pieces in order, without assuming you have built a pipeline before.

If you only want the line-crossing logic in depth, read [People Counting with Line Crossing](post:people-counting-line-crossing). This article is the wider beginner map. The same approach works for traffic; see [counting vehicles with YOLO and OpenCV](post:count-vehicles-with-yolo-and-opencv-traffic-counting).

## The four steps

Every people counter does the same four things:

1. **Detect** people in each frame with a model such as YOLO.
2. **Track** them so the same person keeps the same ID from frame to frame.
3. **Decide** when an ID has crossed a line or entered a zone.
4. **Count** each crossing once and show or store the result.

Skip tracking and you will count the same person many times. Skip the decision step and you only have a number of people visible right now, which is a different question from how many people passed through.

![Four steps, detect, track, decide, count, above a drawing of a person box where the box centre is already past a floor line while the foot point has not reached it.](img:count-people-line-crossing-steps.png "With an angled camera the box centre can cross the line before the person does.")

## Step 1: detect people

Use a pretrained detector and keep only the person class. A pretrained model already knows people, so you do not need to train anything to start. If you later need a model for hard conditions such as a ceiling camera, see [Train YOLO on a Custom Dataset](post:train-yolo-on-a-custom-dataset).

Two settings matter early. The confidence threshold decides how sure the model must be before a box counts. Too low and you get ghost people. Too high and you miss real ones. Start in the middle and tune it on your own footage. The image size matters too: people far from the camera are only a few pixels tall, and a small input size will not see them.

## Step 2: track them

A detector looks at each frame alone. A tracker links boxes across frames so a person walking through the scene is one ID. Trackers such as ByteTrack do this with very little extra code. See [Object Tracking with ByteTrack, Explained](post:object-tracking-bytetrack-explained) for how it works.

Tracking is where most counting errors come from. When two people cross paths, an ID can swap or restart, and a count can double. [Tracker ID Switches and Double Counting](post:tracker-id-switches-and-double-counting) covers why this happens and how to reduce it.

## Step 3: draw a counting line

Pick a line across the doorway or path, drawn so people must cross it. For each tracked ID, remember where its centre point was in the previous frame. When the centre moves from one side of the line to the other, that is a crossing. The side it came from tells you the direction: in or out.

Three details save you a lot of trouble:

- **Use the foot point, not the box centre,** when the camera looks down at an angle. The feet are on the floor, so they cross the line at the right moment.
- **Count each ID once per direction.** Keep a set of IDs already counted, or the count will jump when someone stands on the line.
- **Add a small margin** around the line so a person jittering across it does not count twice.

## Step 4: show and store the count

Draw the line, the boxes and the running totals on the frame with OpenCV so you can see what the system sees. For a real deployment, also write counts to a file or database with a timestamp. A number on a screen cannot be checked later. If you use the supervision library for this, see [which Supervision 0.33 patch to install](post:supervision-0-33-detection-fusion-and-export-fix).

## Check it against reality

A count is a measurement, so test it like one. Record a short clip, count the people by hand, and compare. Do it again in worse conditions: crowds, bright backlight, night. A counter that is right for an empty corridor can be 20 percent off in a crowd. The habit of checking against a hand count is explained in [Why Your Test Set Flatters You](post:why-your-test-set-flatters-you), and [Reduce False Alarms in Production](post:reduce-false-alarms-in-production) covers what to do once it runs all day.

## How much image quality matters for the person class

I scored the pretrained YOLO11s on COCO val2017 and pulled out the person class. AP is the COCO average over IoU 0.5 to 0.95, so it measures detection, not counting accuracy. On all 5,000 images, person AP was 0.469 at input size 320, 0.588 at 640 and 0.576 at 1280.

Then I damaged the first 1,000 images in code and scored them again at 640:

| Damage | Person AP | Person AP50 |
|---|---|---|
| No change | 0.585 | 0.813 |
| Half resolution, scaled back up | 0.552 | 0.779 |
| Quarter resolution, scaled back up | 0.472 | 0.701 |
| Pixel values cut to 25% (simulated dark) | 0.570 | 0.800 |
| Gaussian noise, sigma 20 | 0.502 | 0.732 |
| JPEG quality 20 | 0.427 | 0.654 |
| Motion blur, 9 px | 0.427 | 0.634 |
| Motion blur, 25 px | 0.197 | 0.343 |

In this test motion blur and heavy JPEG compression cost more than darkening the pixels. The darkening is only arithmetic on the pixels, so it has none of the sensor noise or slow shutter of a real night scene. Test your own night footage. The raw JSON files are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc).

## Camera and privacy basics

Place the camera high enough that people do not hide behind each other, and keep the line where people walk in single file if you can. Counting does not need faces. Keep only the numbers where possible, and read [Privacy and Ethics in Camera Analytics](post:privacy-and-ethics-camera-analytics) before you deploy anywhere public.

## Try it without writing code

You can see detection and tracking on a sample clip in the free [CV Test Bench demo](https://mhmasum.dev/cv-test-bench/). For more short explanations, [Easiest Tech on YouTube](https://www.youtube.com/@easiesttech6875) has practical computer vision tips.

## Summary

Detect people, track them, count line crossings once per ID, and check the result against a hand count. Get those four right on a short clip before you think about scale. Most counting bugs are tracking bugs, and most of the rest are camera placement.
