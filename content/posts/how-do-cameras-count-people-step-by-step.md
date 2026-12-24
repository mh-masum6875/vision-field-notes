---
title: "How Do Cameras Count People? A Simple Step-by-Step Explanation"
description: "How do cameras count people without storing faces? A friendly step-by-step explanation of detection, tracking and counting lines, with the common mistakes to avoid."
category: "Video Analytics"
date: 2027-01-18
updated: 2026-12-25
tags: [people-counting, video-analytics, beginners, explained, tracking]
---

Ever wondered how a shop knows how many people came in today? There is no person with a clicker. A camera and a small program do it, and the idea is simpler than it sounds. The hard part is not the idea. The hard part is keeping the count right on a busy, ordinary day.

## The idea in one sentence

Find every person in each frame, follow each one, and add one to the count when someone crosses an invisible line.

That gives four steps: detect, track, check the crossing, and count. I will go through them in order, and then look at where each one breaks.

## Step 1: Find the people (detection)

Video is just many photos per second. For each photo, a detector looks for people and draws a box around each. A popular detector is YOLO, explained in [What Is YOLO?](post:what-is-yolo). For each person it gives you a box, a label ("person") and a confidence score.

At this point the computer knows where people are in this one frame, but not who is who. It has no memory of the frame before.

Two settings matter here. The confidence threshold decides which boxes you keep: too high and you miss people, too low and you count coat racks. The input size decides how much detail the model sees. A smaller input is faster but can lose small or distant people. I measured the speed side of that on a laptop CPU in [How Many FPS Does YOLO Get on a CPU?](post:yolo-cpu-fps-measured-on-a-laptop): about 6 FPS at 640 and 18 FPS at 320 for the whole loop with plain PyTorch. That was one model on one machine, so treat it as an example of the trade-off, not a promise.

## Step 2: Follow each person (tracking)

If you only counted boxes in each frame, one person standing still for a minute would be counted over and over. So a tracker gives each person a number and tries to keep it as they move. Person 7 stays person 7.

Most trackers predict where each person will be in the next frame and match that prediction to the new boxes, mainly by how much the boxes overlap. [ByteTrack explained](post:object-tracking-bytetrack-explained) shows the idea. If you are choosing between the two trackers that ship with Ultralytics, [BoT-SORT vs ByteTrack](post:botsort-vs-bytetrack) explains what each one adds.

The tracker only has a guess to work with. When the guess and the new box do not overlap enough, it gives up and starts a new ID. Most counting errors start here.

## Step 3: Draw an invisible line (crossing)

Pick a line across the door. When a tracked person's feet go from one side to the other, that is a crossing, and the direction tells you in or out. Use the feet, not the middle of the box, because the box centre can pass the line while the person has not. A line is the simplest option. A zone, such as the area in front of a till, works too, and then you count entries to the zone instead of crossings.

The check is small. Remember which side of the line the person's point was on in the last frame, compare it with this frame, and count only when it changed. [Counting People With a Line Crossing](post:people-counting-line-crossing) shows the code and the details. Let each ID count once per direction, or a person who hovers at the line will be counted several times.

## Step 4: Turn crossings into counts

Store only the number and the time, for example "14:05, in, 1". From that you get busiest hours, daily totals and staffing ideas. No faces are needed, and nothing needs to be saved about who someone is. See [Privacy and Ethics in Camera Analytics](post:privacy-and-ethics-camera-analytics).

## Why counts go wrong

Each step has its own failure, and they stack.

**ID splits cause double counts.** The tracker loses someone for a moment and gives them a new number when they come back. If the new ID crosses the line, the same person is counted twice. [Tracker ID Switches and Double Counting](post:tracker-id-switches-and-double-counting) covers why this happens and counting rules that survive it. The opposite also happens: two people walking close together get merged into one track, and you count one instead of two.

**Occlusion hides people.** A person behind a pillar, a shelf or another person is not detected for a while. If the gap is longer than the tracker's memory, they come back as a new ID. Crowds make this worse, because boxes overlap and merge.

**The camera angle decides how much occlusion you get.** A camera at floor level sees people lined up behind each other. A camera mounted high and pointing down at the door sees fewer overlaps, so it usually counts better. Put the counting line where people are spread out, not where they bunch up.

**Dropped or skipped frames break the overlap.** If your program cannot keep up, or you process only every Nth frame to save compute, people move further between the frames the tracker sees. A narrow object loses overlap quickly. By simple geometry, a person 60 pixels wide who moves 4 pixels per frame has a box overlap of about 0.5 when you process every 5th frame and about 0.2 at every 10th. That is a calculation, not a benchmark, and real trackers are a bit more forgiving, but the trend is real. [Frame Skipping: What It Does to Tracking and Counts](post:frame-skipping-and-tracking) works through it.

**A slow loop causes dropped frames.** The model's own speed is only part of the cost, and it depends on settings you can change. In [How Many CPU Threads Does YOLO Need?](post:yolo-cpu-threads-how-many) one forward pass fell from 367 ms with one thread to 117 ms with six in ONNX Runtime. In [YOLO Input Size and CPU Latency](post:yolo-input-size-cpu-latency-measured) the time followed the pixel count closely in the middle of the range. So measure how many frames per second your whole loop really handles, then pick a stride you can justify.

**Nobody checked.** This is the cheapest one to fix, and the next section shows how.

## A simple way to check your counter

1. Record a short clip, ten minutes is plenty, of the real place at a busy time.
2. Count the people in and out by hand. Watch the clip twice if you need to.
3. Run your counter on the same clip.
4. Compare in and out separately. A total that looks right can hide errors that cancel each other out.
5. Look at the misses one by one. Was it a split ID, a missed detection, or a person who stood on the line?

If the numbers are close on a clip from your own camera, you can trust the counter more. If they are not, the list above tells you where to look. Do this once per camera, and again after anyone moves it.

## See it working

Try the [CV Test Bench demo](https://mhmasum.dev/cv-test-bench/) in your browser to watch detection, tracking and counting on sample footage. If you want to build it yourself, follow [Count People With YOLO and OpenCV](post:count-people-with-yolo-and-opencv-beginner-guide). Short videos on this are on the [Easiest Tech YouTube channel](https://www.youtube.com/@easiesttech6875).

## The short version

Detect people, track them with an ID, count when the ID crosses a line, and store only the numbers. Most errors come from the tracker losing or swapping IDs, so keep the camera high, keep the frame rate up, and check against a hand count.
