---
title: "Crop to a Region of Interest Before Inference: Pitfalls"
description: "Cropping to a region of interest can save compute and cut false alarms, but box coordinates, edge cuts and object size change. How to avoid bugs."
category: "Video Analytics"
date: 2026-12-02
updated: 2026-12-25
tags: [roi, cropping, inference, coordinates, video-analytics]
---

Many cameras see more than the job needs. A doorway counter only cares about the strip around the door. A parking monitor only needs the bays. Cropping the frame to that region before the detector runs is a tempting shortcut: fewer pixels to process, and nothing outside the region can produce a false alarm.

It works, but it comes with a few traps that cost people an afternoon each. This post goes through them in the order you will probably meet them.

## What cropping buys you

- **Less work per frame.** A 640 by 480 crop of a 1280 by 720 frame is a third of the pixels (`640*480 / (1280*720)`). How much faster that makes your pipeline depends on where your time goes, so measure it. If decoding dominates, a crop after decode saves nothing there. See [Profiling a Python Vision Pipeline](post:profiling-a-python-vision-pipeline).
- **Larger objects for the same model input.** A crop is scaled down less than the full frame to fit the model input, or not at all. When you were losing small objects to downscaling, a crop is one of the ways to keep them. The other is a higher input size; [Input Resolution or Model Size](post:input-resolution-or-model-size) compares them.
- **No detections where you do not care.** Fewer boxes outside the region means fewer rules to filter later.

## Trap 1: coordinates are relative to the crop

The detector returns boxes in the coordinates of the image it was given. If you give it a crop, the boxes are in crop coordinates. Pass them straight to a zone check or a drawing function and everything lands near the top-left of the frame.

![A frame with a crop rectangle: the correct box sits inside the crop, a buggy copy of the same box sits near the top-left corner](img:crop-to-roi-before-inference-offset.png)

The fix is to add the crop's top-left corner back:

```python
import numpy as np

x0, y0, w, h = 400, 150, 640, 480
crop = frame[y0:y0 + h, x0:x0 + w]      # a view of the frame, not a copy

boxes_crop = np.array([[100, 80, 220, 300]], float)   # x1, y1, x2, y2 from the detector
boxes_frame = boxes_crop + np.array([x0, y0, x0, y0])
# -> [[500., 230., 620., 450.]]
```

If you also resize the crop before inference, undo the scale first and then add the offset:

```python
sx, sy = w / 320, h / 240   # crop was resized to 320x240
boxes_frame = boxes_small * np.array([sx, sy, sx, sy]) + np.array([x0, y0, x0, y0])
```

I ran both snippets on a 1280 by 720 test array; the two routes give the same frame box, as they should. Add one test like this to your project so the offset cannot be forgotten.

## Trap 2: objects cut by the crop edge

A person standing half inside the crop is detected as a person whose box ends at the crop edge. The box is shorter than the real person, the centre moves, and the tracker may see a different object than it saw a frame earlier. Two practical rules:

1. **Make the crop a bit larger than the region you care about** and apply the real region as a polygon afterwards. The extra margin should be about the size of the objects you track.
2. **Mark boxes that touch the crop edge** and treat them with less trust. For counting, you can ignore them until they move inward.

```python
def touches_edge(b, w, h, margin=2):
    return (b[:, 0] <= margin) | (b[:, 1] <= margin) | (b[:, 2] >= w - margin) | (b[:, 3] >= h - margin)
```

## Trap 3: the model has not seen this view

A detector trained on full scenes learned objects in context. A tight crop can remove context that helped it, for example the floor under a person's feet. Test on your own footage with and without the crop before assuming it is free. Use the same clips for both and compare the same events, not just the number of boxes; [Measuring Video Analytics by Events, Not Frames](post:evaluate-video-analytics-by-events) explains how.

## Trap 4: the crop moves

If the camera shifts, a fixed pixel crop now covers something else. A crop is a stored pixel rectangle, so it breaks the same way a zone does. See [Detecting a Dirty, Blocked or Moved Camera](post:detect-dirty-blocked-moved-camera) for a check you can run.

## A timing test: the crop was not automatically faster

I shrank one photograph of a street (the `bus.jpg` sample that ships with Ultralytics, four people and a bus), pasted it at four sizes onto a flat grey 1920x1080 frame, and ran YOLO11s in PyTorch on a Ryzen 5 4600H laptop (6 cores, 12 threads, CPU only with the laptop's RTX 3050 left unused, Windows 11) with other programs running. The crop is a 640x640 square around the pasted picture. Confidence threshold 0.25.

| Picture height in frame | Full frame at 640 | Crop at 640 | Crop at 480 | Crop at 320 |
|---|---|---|---|---|
| 162 px | 97 ms, 4 people | 151 ms, 3 | 105 ms, 3 | 59 ms, 3 |
| 270 px | 102 ms, 3 people | 166 ms, 4 | 106 ms, 3 | 89 ms, 4 |
| 378 px | 124 ms, 3 people | 185 ms, 4 | 110 ms, 4 | 85 ms, 4 |
| 540 px | 138 ms, 3 people | 153 ms, 4 | 97 ms, 4 | 59 ms, 4 |

![Grouped bars of time per frame for full frame and three crop input sizes](img:crop-to-roi-before-inference-measured.png)

The crop at 640 was slower than the full frame in every row. Ultralytics letterboxes a 16:9 frame to about 640x384 before the model sees it, while a square crop stays 640x640, which is about 1.7 times as many pixels. A crop saves time when you also lower the input size, or when the crop has a shape that pads less.

On detections the result is mixed. At the smallest size the full frame found all four people but with a mean confidence of 0.40, and the crop found three at 0.79. At the three larger sizes the crop at 640 found all four and the full frame found three. This is one photograph on a grey background, so read it as a reason to test, not as a rule. Script: [week_suite4.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/week_suite4.py). Numbers: `crop_roi.json` in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_2026-12-25b).

## Crop or mask?

Cropping removes pixels outside a rectangle. If the region is not a rectangle, you can still crop to its bounding box and then drop detections whose test point is outside the polygon. That keeps the model input simple and puts the shape logic where it is easy to read. [Zone Intrusion and Dwell Time Alerts](post:zone-intrusion-and-dwell-time) covers the point-in-polygon part. Blacking out the pixels outside the polygon is another option, but it adds hard edges the model never saw in training, so test it before trusting it. On fisheye footage the region may need dewarping first; see [fisheye and 360 camera analytics](post:fisheye-and-360-camera-analytics).

## Checklist

- Store the crop rectangle in the camera's configuration, with the frame size it was drawn on.
- Add the crop offset (and undo any resize) before using boxes anywhere else.
- Leave a margin around the region and filter with a polygon afterwards.
- Flag boxes that touch the crop edge.
- Compare crop and full-frame on the same recorded clips before switching.

Primary reference: [NumPy documentation on copies and views](https://numpy.org/doc/stable/user/basics.copies.html).
