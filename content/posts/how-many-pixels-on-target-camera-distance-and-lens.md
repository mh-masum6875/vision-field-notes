---
title: "Pixels on Target: Camera Detection Distance and Lens Choice"
description: "Work out how many pixels an object covers at a given distance from the lens, image width and field of view, and what happens to it when the model shrinks the frame."
category: "Edge Hardware and Deployment"
date: 2026-11-30
updated: 2026-12-25
tags: [cameras, lens, resolution, small-objects, planning]
---

"Will it detect a person at 20 metres?" is one of the most common questions before an installation, and it has no answer until you know how many pixels that person will cover. A detector does not see metres. It sees a patch of pixels, and below some size the patch is too small to recognise.

<figure style="max-width:315px;margin:1.5rem auto;text-align:center"><iframe width="315" height="560" src="https://www.youtube-nocookie.com/embed/OKzLV_PHiu8" title="Watch: pixels on target in 20 seconds" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border:0;max-width:100%"></iframe><figcaption>Watch: pixels on target in 20 seconds. <a href="https://www.youtube.com/@easiesttech6875">More on YouTube</a></figcaption></figure>

<figure style="max-width:640px;margin:1.5rem auto;text-align:center"><iframe width="640" height="360" src="https://www.youtube-nocookie.com/embed/sSGGahLXn9Q" title="Edge AI Fails in the Field: 4 fixes for power, pixels, tracking and zones" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border:0;max-width:100%;aspect-ratio:16/9;height:auto"></iframe><figcaption>Video: Edge AI Fails in the Field, the four causes and fixes in 8 minutes. <a href="https://www.youtube.com/watch?v=sSGGahLXn9Q">Watch on YouTube</a> or see <a href="https://www.youtube.com/@easiesttech6875">more on the channel</a>.</figcaption></figure>

The good news is that the number is easy to estimate with one formula, before you buy anything.

## The formula

Start from the camera's horizontal field of view (HFOV) and the image width in pixels. The focal length in pixels is:

```
focal_px = (image_width_px / 2) / tan(HFOV / 2)
```

Then the width of an object in the image is approximately:

```
object_px = focal_px * object_width_m / distance_m
```

This assumes the object faces the camera and sits near the centre, so treat it as a planning estimate. Wide lenses stretch objects near the edges, and a person seen at an angle is narrower than a person seen head-on. Lens distortion changes things further, especially on very wide lenses. For a fisheye lens the estimate breaks down further; see [analytics on fisheye and 360 cameras](post:fisheye-and-360-camera-analytics).

## A worked example

These numbers are only an illustration of the formula, not a measurement. Take a camera with a 1920 pixel wide image and a person about 0.5 m wide.

- **Wide lens, 90 degree HFOV.** focal_px = 960 / tan(45 degrees) = 960. At 20 m the person covers about 960 x 0.5 / 20 = 24 pixels. At 10 m, about 48 pixels.
- **Narrower lens, 60 degree HFOV.** focal_px = 960 / tan(30 degrees), about 1663. At 20 m the person covers about 42 pixels.

![Line chart of the width of a 0.5 metre wide person in pixels against distance from the camera, for a 90 degree and a 60 degree lens on a 1920 pixel wide image. The narrower lens gives larger objects at every distance, and both curves fall quickly as distance grows.](img:how-many-pixels-on-target-camera-distance-and-lens-width-vs-distance.png "Computed with the formula above for a 0.5 m wide object. The narrower lens gives about 1.7 times the pixels at the same distance but sees less of the scene.")

The narrower lens gives more pixels on the person, but it also sees a smaller part of the scene. That trade is the whole lens decision: coverage against detail.

## Then the model shrinks the frame

Most detectors do not read your full-resolution frame. They resize it to a fixed input size, often a few hundred pixels across. If the frame is 1920 wide and the model input is 640 wide, everything shrinks to one third. The 24 pixel person in the wide-lens example becomes about 8 pixels at the model's input. Reading text needs even more pixels per character; see [reading text from video](post:ocr-in-video-pipelines).

So two checks matter, not one:

1. How many pixels does the object cover in the camera image?
2. How many does it cover after the resize your pipeline actually does?

This is why [input resolution can matter as much as model size](post:input-resolution-or-model-size). Running at a higher input size, or cutting the frame into tiles, keeps more of those pixels, at a cost in speed. The tiling approach and its side effects are covered in [Class Imbalance and Small Objects](post:class-imbalance-and-small-objects).

## Measured: object size and input size

COCO splits objects by area in the original image: small is under 32 x 32 pixels, medium is up to 96 x 96, and large is anything above that. This is YOLO11s on all 5,000 val2017 images:

| Input size | AP small | AP medium | AP large |
|---|---|---|---|
| 320 | 0.133 | 0.406 | 0.613 |
| 640 | 0.278 | 0.502 | 0.625 |
| 896 | 0.313 | 0.520 | 0.578 |
| 1280 | 0.343 | 0.506 | 0.422 |

Going from 320 to 640 more than doubles the score on small objects. Above 640 small objects keep improving slowly while large ones eventually get worse, probably because they end up much bigger than what the model saw in training (that reason is my guess, I did not test it). The raw JSON files are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc).

## What size is enough?

There is no universal number, and I would not trust one from a blog post. It depends on the model, the object, the background and the lighting. The way to find out for your case:

1. Take real footage from the planned camera position, or one like it.
2. Measure the object's width in pixels at several distances.
3. Run your model and note the distance where detections become unreliable.
4. Convert that distance to pixels at the model's input. That is your working minimum.

Do this on your own test clips, not on a clean dataset. [Site surveys before promising results](post:site-surveys-before-promising-results) explains why the real site matters, and [customer footage does not match the demo](post:customer-footage-does-not-match-the-demo) shows what happens when it is skipped.

## Using the numbers to choose

- **Need to cover a wide area?** Use a wide lens and accept fewer pixels per object, or use several cameras.
- **Need detail at a distance?** Use a narrower lens, or a higher-resolution sensor. More sensor pixels give more detail only if your pipeline keeps them, and decoding and inference cost grows with them.
- **Detection zone is a specific doorway or lane?** Aim the camera at that area and size the lens to fill it, rather than watching everything.
- **Cannot change the hardware?** Work out the farthest distance you can honestly cover, and tell the client. See [Choosing a Camera for Computer Vision Projects](post:best-cameras-for-computer-vision) for what else to check.

Mounting height and tilt also matter. A camera looking down from above sees people foreshortened, and a camera at head height sees them side-on, so the same formula gives different working distances.

## Checklist

- [ ] Image width in pixels and the lens's real HFOV are known
- [ ] Object width in pixels is estimated at near, middle and far distances
- [ ] The resize to the model's input size is included in the estimate
- [ ] The working minimum size was found on real footage, not assumed
- [ ] The farthest honest detection distance is written down for the client

## Next steps

If the numbers say the far end is not feasible, say so early. [Turning down a computer vision project](post:turning-down-a-computer-vision-project) covers how.

## Related reading

- [How Low Can Camera Resolution Go Before YOLO Suffers?](post:low-resolution-camera-yolo-accuracy)
