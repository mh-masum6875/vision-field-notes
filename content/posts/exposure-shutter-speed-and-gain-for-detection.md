---
title: "Camera Exposure, Shutter Speed and Gain for Detection"
description: "How exposure time causes motion blur, why gain adds noise, and how to choose camera settings for detection instead of leaving everything on auto."
category: "Edge Hardware and Deployment"
date: 2026-11-30
updated: 2026-12-26
tags: [cameras, exposure, motion-blur, low-light, settings]
---

Cameras ship with automatic exposure because it makes a pleasant picture for a human. A detector does not care whether the picture is pleasant. It cares whether the object is sharp and has enough contrast. Those two goals pull in different directions, and the auto settings usually pick the human one.

Three settings control most of what the model gets: exposure time, gain, and aperture. This article explains what each one does to the image, and how to choose them for detection. For the wider choice of hardware, see [Choosing a Camera for Computer Vision Projects](post:best-cameras-for-computer-vision).

## The three settings, and what each costs

**Exposure time** (the shutter speed) is how long the sensor collects light for each frame. A longer time gives a brighter image. The cost is motion blur: anything that moves during the exposure smears across the frame.

**Gain** amplifies the signal after it is collected. A higher gain gives a brighter image without a longer exposure. The cost is noise, which looks like grain and washes out fine detail.

**Aperture** is how wide the lens opens. A wider opening lets in more light, which allows a shorter exposure. The cost is a shallower depth of field, and on many fixed security cameras you cannot change it.

In low light you cannot have everything. Auto exposure usually lengthens the exposure first, because that gives a cleaner picture to the eye. For a moving subject, that is the wrong trade.

## How much blur will you get?

The blur in pixels is roughly:

```
blur_px = object_speed_px_per_s * exposure_time_s
```

An example, with made-up numbers to show the idea: a person crosses a 1920 pixel wide frame in 4 seconds, which is about 480 pixels per second. With an exposure of 1/30 s, the blur is about 16 pixels. With 1/250 s it is about 2 pixels. The same walker is a smear in one case and nearly sharp in the other.

![Line chart of motion blur in pixels against exposure time, for objects moving at 120, 480 and 960 pixels per second. Blur grows in a straight line with exposure time, so shorter exposures give much less blur, and faster objects blur more.](img:exposure-shutter-speed-and-gain-for-detection-blur-vs-exposure.png "Computed from blur = speed x exposure time, for three example speeds in the image. Halving the exposure time halves the blur.")

Blur matters more when the object is already small. A 16 pixel smear on a 24 pixel person removes most of the shape. Check [how many pixels the object covers](post:how-many-pixels-on-target-camera-distance-and-lens) first, then decide how much blur you can accept.

The effect on a detector is not gradual in the way you might hope. Mild blur lowers the score, heavier blur can change the predicted class, and heavy blur removes the detection. The blurred-worker example in the camera guide shows this on a real frame.

## So choose a short exposure, and pay for it with light

For moving subjects, the usual approach is:

1. **Set a maximum exposure time** the camera is allowed to use. Many IP cameras let you cap the shutter, so auto exposure cannot lengthen it past your limit.
2. **Let gain rise** to make up the brightness, up to the point where noise starts to hurt. Look at a night frame at full size, not the web preview.
3. **Add light** if the image is still too dark. More light helps both blur and noise, without giving up depth of field. Even modest extra lighting at a doorway or gate often helps more than a better model.

If the scene is slow, such as a parked-vehicle check or a sleeping-area monitor, you can allow a longer exposure and keep the noise down. The right setting depends on the speed of what you need to detect.

## Other things auto mode gets wrong

- **Backlight and bright windows.** Auto exposure may expose for the bright area and turn people into silhouettes. Wide dynamic range (WDR) modes help, but they can add artefacts around moving objects, so test them.
- **Flicker.** Some artificial lights flicker at a rate tied to the mains frequency. Short exposures can then show bands or frames that alternate in brightness. Check footage at your chosen exposure, under the real lights.
- **Day and night switching.** When the camera changes mode, exposure and colour change suddenly. See [Day/Night Switching and the IR-Cut Filter](post:day-night-switching-ir-cut-filter) and [Variable Frame Rate at Night](post:variable-frame-rate-at-night).
- **Noise reduction.** Strong in-camera noise reduction can smear moving objects and remove detail. Try lower settings and compare frames.
- **Compression.** Dark, noisy frames compress badly, and heavy compression adds its own artefacts.

## Measured: blur, noise and darkness

This is the pretrained YOLO11s on the first 1,000 COCO val2017 images at input 640. AP is the COCO average over IoU 0.5 to 0.95. I applied each effect in code and scored the images again.

| Setting | AP | AP small | AP large |
|---|---|---|---|
| No change | 0.458 | 0.303 | 0.669 |
| Motion blur, 5 px | 0.408 | 0.211 | 0.659 |
| Motion blur, 9 px | 0.311 | 0.110 | 0.591 |
| Motion blur, 15 px | 0.191 | 0.052 | 0.422 |
| Noise, sigma 10 | 0.432 | 0.277 | 0.656 |
| Noise, sigma 20 | 0.374 | 0.202 | 0.579 |
| Noise, sigma 40 | 0.228 | 0.107 | 0.361 |
| Pixel values cut to 40% | 0.454 | 0.293 | 0.661 |
| Pixel values cut to 15% | 0.417 | 0.245 | 0.631 |

Blur from a slow shutter costs far more than the darker image a fast shutter gives, as long as the dark image stays clean. In a real camera it does not stay clean, because raising the gain adds noise. The blur here is a straight horizontal line and the noise is plain Gaussian, so treat the table as a direction and not as a prediction for your camera. The raw JSON files are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc).

## How to test settings properly

1. Record short clips of the same scene with a few different exposure caps and gain limits, at the times of day that matter.
2. Include movement at realistic speeds, such as someone walking or a vehicle passing.
3. Run your detector on each clip and compare detection rates and scores, as well as how the frames look.
4. Keep the winning settings in your camera configuration notes, per camera. [Per-camera configuration at scale](post:per-camera-configuration-at-scale) covers how to keep that manageable.

Run the same test again after a firmware update, because defaults can change.

## Checklist

- [ ] Maximum exposure time is capped, not left fully automatic
- [ ] Gain limit chosen by looking at night frames at full size
- [ ] Extra lighting considered before accepting poor settings
- [ ] Backlit and flickering areas tested on real footage
- [ ] Settings recorded per camera and re-tested after updates

## Next steps

Build night and bad-weather clips into your test set so setting changes are measured, not guessed: [Night and Bad-Weather Test Set](post:night-and-bad-weather-test-set).

Primary reference: [Axis troubleshooting guide for image quality](https://help.axis.com/troubleshooting-image-quality).
