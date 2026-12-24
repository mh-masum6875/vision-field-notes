---
title: "People Counting with Line Crossing: A Practical Tutorial"
description: "Build a people counter with line crossing: use tracks, check which side of a line a point is on, count direction and avoid double counting."
category: "Video Analytics"
date: 2026-10-24
updated: 2026-12-08
tags: [people-counting, tracking, line-crossing, opencv, video-analytics]
---

<figure style="max-width:640px;margin:1.5rem auto;text-align:center"><iframe width="640" height="360" src="https://www.youtube-nocookie.com/embed/n4fB7VbmTzQ" title="Why AI miscounts people: tracking, line crossing and double counting explained" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border:0;max-width:100%;aspect-ratio:16/9;height:auto"></iframe><figcaption>Video: why AI miscounts people, and how tracking and line crossing fix it. <a href="https://www.youtube.com/watch?v=n4fB7VbmTzQ">Watch on YouTube</a>.</figcaption></figure>

<figure style="max-width:640px;margin:1.5rem auto;text-align:center"><iframe width="640" height="360" src="https://www.youtube-nocookie.com/embed/hE_aXAX1y9k" title="CV Test Bench demo: people counting, dwell time, zone alerts and bottle counting" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border:0;max-width:100%;aspect-ratio:16/9;height:auto"></iframe><figcaption>Video: free CV Test Bench demo with people counting, dwell time and zone alerts on AI-generated sample footage. <a href="https://www.youtube.com/watch?v=hE_aXAX1y9k">Watch on YouTube</a>.</figcaption></figure>

Counting how many people enter or leave an area is one of the most requested video analytics features. The standard approach is a virtual line drawn across a doorway or corridor. Each time a tracked person crosses the line, a counter changes. It sounds simple, and the geometry is. The difficulty is everything around it: unstable tracks, people lingering on the line, and proving that your numbers are right.

## What you need

- A detector for people and a tracker that gives each person a stable ID. If tracking is new to you, read [Object Tracking Explained: SORT, ByteTrack and Friends](post:object-tracking-bytetrack-explained) first.
- A line defined by two points in image coordinates.
- A decision on which direction counts as "in" and which as "out".
- A camera position that suits counting. An overhead or steep downward view reduces occlusion compared with a side view at head height.

## The geometry: which side of the line

For a line from point A to point B, you can tell which side a point P is on using the sign of a cross product:

```python
def side(a, b, p):
    # returns >0 on one side of the line, <0 on the other, 0 on the line
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
```

If the sign for a track's previous position differs from the sign for its current position, the track moved across the infinite line through A and B. The sign change also tells you direction: positive to negative is one direction, negative to positive is the other. Which one you call "in" is a convention you choose when you set up the camera, so document it.

Because the cross product describes an infinite line, add a check that the crossing happened within the segment between A and B. Otherwise a person walking past the end of your line, far from the door, gets counted. A simple way is to project the point onto the segment and make sure the projection falls between the endpoints.

## Which point of the box to use

Do not use the box centre by default. For a person, the bottom centre of the box (roughly the feet) corresponds to a position on the floor, which makes a line on the floor meaningful. Using the centre of a tall box shifts the apparent crossing position depending on the person's distance from the camera. If your view is overhead, the centre may be fine. Pick one point and use it consistently.

## The counting loop

For each frame:

1. Get tracked boxes with IDs.
2. For every ID, compute its reference point and the side value.
3. Compare with the side value stored for that ID in the previous frame.
4. If the sign changed and the crossing is within the segment, increment the matching counter and record that ID.
5. Store the new side value.

```python
last_side = {}
counted = {}   # track id -> frame index of last count
count_in = 0
count_out = 0

def update(tid, point, frame_idx, a, b, cooldown=60):
    global count_in, count_out
    s = side(a, b, point)
    if s == 0:        # exactly on the line: keep the last known side
        return
    prev = last_side.get(tid)
    last_side[tid] = s
    if prev is None:
        return
    if (prev > 0) != (s > 0):
        if frame_idx - counted.get(tid, -10**9) < cooldown:
            return
        counted[tid] = frame_idx
        if prev > 0:
            count_out += 1
        else:
            count_in += 1
```

This is a sketch, not a finished product. It leaves out the segment check and cleanup of old IDs, and the cooldown value is in frames, so it depends on your frame rate.

![Overhead view of an empty room with a green counting line across the floor. Coloured trails of foot points for tracks 1, 5 and 6 cross the line upward, each crossing circled; a short track 4 near the back wall does not cross. A counter reads in 3, out 0.](img:people-counting-line-crossing-real-tracks.jpg "Bottom-centre points of three people crossing a counting line, counted with the side test and a per-ID cooldown. Notice the flat start of each trail: while a person's feet are below the image edge, the box is cut off and the point sticks to the border. Footage: Intel IoT DevKit sample videos (CC BY 4.0). Detections: YOLOv8n.")

## Common double-counting problems

**Jitter on the line.** A person standing on the line produces boxes that wobble. The reference point crosses back and forth and the counter climbs. Fixes: require the point to move a minimum distance beyond the line before counting (hysteresis, using two parallel lines or a margin), and apply a per-ID cooldown as above.

![Line chart of a foot point's signed distance to the counting line over 12 seconds. It approaches, wobbles around zero for six seconds, then moves away. 43 orange tick marks show plain sign-change counts; with a 15 pixel margin band there is one count.](img:people-counting-line-crossing-jitter-hysteresis.png "A person pausing on the line produces 43 sign changes but only one real crossing; requiring the point to leave a margin band fixes it. Illustrative simulated track, not measured data.")

**ID switches.** If a person gets a new ID just after crossing, you can count them twice, or not at all. Tracking errors are the largest source of counting error. Reduce them with a good camera angle, a strong detector, and tracker settings that keep lost tracks alive through short occlusions.

![A schematic corridor seen from the side, with a vertical counting line and a shaded margin band either side of it. One person walks up to the line, hesitates and sways across it, then carries on through. Three times while they are stationary the detection drops out, and each time the tracker gives them a new ID: 1, then 2, 3 and 4. A naive counter that counts every ID crossing climbs to 3. A counter that re-links the fragments and requires the person to leave the margin band counts 1.](vid:line-crossing-loitering.mp4 "Schematic, not footage. Both counters see exactly the same detections; only the rule differs.")

Watch the ID label in that clip. It reaches **4** for one person who walked through once, and the naive counter ends on **3**.

The per-ID cooldown described above does not save you here, and that is worth understanding. A cooldown is keyed on the ID, and the ID is exactly what keeps changing. The fix has to happen one level down: re-link a track that reappears close in space and time to one that just vanished, so the state survives the blink. Then the margin rule has something stable to work with, and the count comes out at 1.

**Groups.** Several people walking together can merge into one detection or hide each other. A steeper camera angle helps most. Some systems count by area flow rather than by individual boxes in very dense scenes, but that is a different method.

**People who approach and turn back.** A person who touches the line and returns should not count as a full pass. Requiring a minimum travel distance on both sides of the line, or confirming that the track existed on one side for several frames before and on the other for several after, handles this.

**Staff, prams, trolleys, and bags.** Decide in advance what counts as a person and whether children or staff are excluded. A detector class cannot make these business decisions for you.

## Direction and net occupancy

With two counters (in and out), you can compute occupancy as in minus out, but errors accumulate. A missed entry and a missed exit do not cancel on average the way people expect, and the drift grows over a day. If occupancy matters, reset against a known value at quiet times, such as when the area is closed, or estimate occupancy independently from a count of people inside the zone. For zone-based logic see [Zone Intrusion and Dwell Time Alerts](post:zone-intrusion-and-dwell-time).

## Validating the counter

Never ship a counter based on how the demo looks. Validate it like this:

1. Record several clips from the real camera in realistic conditions: busy and quiet periods, daylight and night if the site operates then, groups, and unusual cases.
2. Count the true crossings by hand, in each direction, for each clip.
3. Run your counter and compare in and out separately.
4. Look at each error to find its cause: missed detection, ID switch, group, jitter.

Report error as the difference between the system count and the manual count over a meaningful number of crossings, per direction. A single total can hide errors that cancel each other out (one missed in and one false in). Because accuracy depends on camera placement and traffic, a figure from one site does not transfer to another, so validate on each installation. The same method applies to vehicles; see [counting vehicles with YOLO and OpenCV](post:count-vehicles-with-yolo-and-opencv-traffic-counting) for lanes and vehicle classes.

Also test with the frame rate you will actually use. If you skip frames to save compute, a fast walker may move too far between frames for the tracker to link them.

## Placement tips

- Put the line where people have to pass in a clear direction, not where they stop (such as in front of a counter or a door that people hold open).
- Keep the line away from the image edges, where boxes are cut off.
- Make sure lighting is stable. Strong backlight from a glass door can turn people into silhouettes the detector misses.
- Keep the camera mount rigid. A camera that moves a little each time someone slams a door shifts your line relative to the scene.
- Think about privacy: counting does not need face detail, so use a resolution and angle that avoids capturing it. See [Privacy and Ethics in Camera Analytics](post:privacy-and-ethics-camera-analytics).

## Checklist

- Use tracked IDs, not raw detections.
- Use a floor-level reference point such as the bottom centre of the box.
- Detect side changes with a cross product and check the segment bounds.
- Add hysteresis and a per-ID cooldown.
- Define and document the in/out direction.
- Validate against hand-counted clips, per direction.
- Re-validate on every new camera position.

Next steps: look at [Zone Intrusion and Dwell Time Alerts](post:zone-intrusion-and-dwell-time) for area-based rules, and [Reducing False Alarms in Production Video Analytics](post:reduce-false-alarms-in-production) for keeping counts and alerts trustworthy.

New to this? The [beginner walkthrough for counting people](post:count-people-with-yolo-and-opencv-beginner-guide) covers the whole path.

Primary reference: the [Ultralytics object counting guide](https://docs.ultralytics.com/guides/object-counting/).
