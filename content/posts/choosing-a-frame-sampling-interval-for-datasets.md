---
title: "How Often to Sample Video Frames for a Detection Dataset"
description: "Choose a video frame sampling interval by time, not frame count: how many frames you get, why neighbours add little, and when to sample more densely."
category: "Datasets and Training"
date: 2026-12-04
updated: 2026-12-08
tags: [dataset, frame-sampling, video, labelling, data-collection]
---

You have hours of recorded video and you need images to label. The first decision is how often to take a frame. Too often and you pay a labeller to draw the same box fifty times. Too rarely and you miss the rare situations the model needs. There is no universal right number, but there is a sensible way to choose one.

## Think in seconds, not frames

"Every 10th frame" means something different on a 30 fps camera, a 15 fps camera and a camera that drops to 5 fps at night (see [When the Camera Changes Its Frame Rate at Night](post:variable-frame-rate-at-night)). "One frame every 2 seconds" means the same thing on all of them, so use seconds in your plan and your config.

The arithmetic is simple. One hour is 3,600 seconds, so sampling every N seconds gives 3,600 / N frames per hour of video, whatever the frame rate.

![Bars showing frames kept per hour of video for intervals from 0.5 seconds to 30 seconds](img:choosing-a-frame-sampling-interval-for-datasets-frames-per-hour.png)

Sampling every 5 seconds gives 720 frames per hour. Ten cameras for a day at that rate is 720 * 24 * 10 = 172,800 images, which is already far more than anyone will label. So the real question is not how many frames you can extract, it is how many you can afford to label and review.

## Why close neighbours add little

Two frames half a second apart in a corridor show the same people in almost the same places. Labelling both teaches the model close to nothing the first did not, and it creates a leakage problem if the two end up in different splits. [Train/Validation Split for Video Frames](post:train-val-test-split-video-frames) explains that, and [Deduplicating Video Frames Before Labelling](post:deduplicating-video-frames-before-labelling) shows how to remove near-copies after sampling.

How close is too close depends on how fast the scene changes:

- A quiet corridor or a parking lot changes slowly. Every 5 to 10 seconds is often plenty to start with.
- A busy entrance or a road with moving vehicles changes quickly, so each frame is more different from the last one, and a shorter interval keeps more variety.
- A conveyor belt or a production line repeats the same thing. Here you may want a long interval and then sampling driven by events, not by time.

Treat those as starting points to adjust by looking at the result, not as tested values. Open a contact sheet of the sampled frames. If you can hardly tell neighbours apart, lengthen the interval. If whole situations fall between samples, shorten it or add event-based sampling.

## Reading by time in code

Seeking by timestamp with OpenCV can be unreliable for some codecs, so the safe way is to read frames in order and keep one whenever the clock has passed the next sample time:

```python
import cv2


def sample_every_seconds(path, every_s):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps or fps <= 0:
        fps = 25.0              # some sources report 0, so supply a known value
    kept, idx, next_t = [], 0, 0.0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        t = idx / fps
        if t >= next_t:
            kept.append((idx, round(t, 2)))   # save the frame here in real use
            next_t += every_s
        idx += 1
    cap.release()
    return kept
```

I ran this on a 10-second, 25 fps test clip I generated. With `every_s=2` it kept frames 0, 50, 100, 150 and 200, and with `every_s=0.5` it kept 20 frames, as expected. If your camera has a variable frame rate, the container's reported fps is only an average. In that case use the presentation timestamp of each frame, for example with PyAV or ffmpeg, instead of `idx / fps`.

## Do not sample evenly across everything

Even sampling over all the footage wastes labels on the common case. Three adjustments help:

1. **Spread across cameras and times of day.** Take a similar number of frames from each camera and each lighting condition, not in proportion to how many hours each one recorded. Night footage is a small part of the recording and a big part of the failures.
2. **Add frames from where the model is unsure or wrong.** Once you have a first model, pull frames with low-confidence detections or with false alarms from production. [Hard Negative Mining from Production Footage](post:hard-negative-mining-from-production) covers that loop.
3. **Keep a separate, evenly sampled set for evaluation.** Training samples can be skewed on purpose. The test set should reflect how the cameras really behave, so sample it evenly in time, and only after splitting by clip or by day.

## Record the sampling plan

Write down the interval, the cameras, the date range and the rule you used for each source. When a client asks why a certain situation is missing, or when you rebuild the dataset next quarter, this note saves a day. It also belongs next to the dataset version; see [Versioning Datasets and Models Together](post:versioning-datasets-and-models).

## Checklist

- Plan in seconds. Frames per hour = 3,600 / interval.
- Start sparse, look at a contact sheet, then adjust.
- Balance cameras and lighting conditions on purpose.
- Add mined frames from model errors on top of the even sample.
- Split by clip or day before you build the test set.
- Write down the sampling plan with the dataset version.

Primary reference: [PyAV documentation on time and timestamps](https://pyav.basswood.io/docs/stable/api/time.html).
