---
title: "Ultralytics 8.4.228: New max_det and retina_masks Defaults"
description: "Ultralytics 8.4.228 changed two prediction defaults. What changed, what can break in exported models and segmentation code, and how to keep the old behaviour."
category: "YOLO and Detection Basics"
date: 2026-12-07
updated: 2026-12-08
tags: [news, ultralytics, yolo, export, segmentation]
retired: true
---

Ultralytics 8.4.228, released on 6 December 2026, changes two defaults. Prediction, tracking and most exports now keep up to 1000 detections per image instead of 300. Segmentation masks now come back at the original image size, because `retina_masks` is `True` unless you say otherwise. To get the old behaviour, pass `max_det=300` and `retina_masks=False`.

*Last checked 7 December 2026.*

You can upgrade without editing a line of your code and still get different output. That matters most if you read exported model outputs by fixed shape, or process mask arrays directly.

## What changed

According to the [release notes](https://github.com/ultralytics/ultralytics/releases/tag/v8.4.228) and the [pull request behind the change](https://github.com/ultralytics/ultralytics/pull/27217), `max_det` now depends on the mode when you leave it unset.

| Mode | Before | From 8.4.228 |
| --- | --- | --- |
| Predict, track, Solutions, auto-annotation | 300 | 1000 |
| Export (most formats) | 300 | 1000 |
| Export to Sony IMX500 | 300 | 500 |
| Validation, including during training | 300 | 300 |

Validation can still raise its limit above 300 when a dataset has images with more labelled objects than that. A value you pass yourself is now kept in every mode.

Two cases are listed as unchanged. RT-DETR still returns at most 300, because its decoder has 300 queries. Hailo export does not take `max_det`, and its decoding still keeps the top 300.

The reason given is that dense scenes were being cut off at 300 without any sign of it, and that inference-size masks did not line up with the original image.

## What can break in exported models

If you export with `nms=False` or `nms=True`, the output has a new shape. The pull request gives the example of a detection output going from `(1, 300, 6)` to `(1, 1000, 6)`. C++ or mobile code that allocates 300 rows, or loops over exactly 300, needs either an update or a fixed limit at export:

```python
from ultralytics import YOLO

model = YOLO("yolo26n.pt")
model.export(format="onnx", nms=False, max_det=300)
```

A default export, with `nms` left unset, keeps its old shape. A model you exported earlier also keeps the limit it was built with, so nothing changes until you export again.

There is a second catch for dynamic, NMS-free exports. The limit is fixed inside the graph, so the input has to be large enough to produce at least that many candidate positions. The pull request reports that with ONNX Runtime the smallest working square input rises from 128 to 224 pixels, and that sizes such as 160 and 192 now fail with a TopK error. Setting `max_det=300` at export restores the old range.

If you are new to the export step, see [exporting YOLO to ONNX and running it](post:export-yolo-to-onnx).

## What changes for segmentation masks

`masks.data` now matches the size of your original image. The example in the pull request is `(5, 1080, 810)` where it used to be `(5, 640, 480)`.

This is convenient if you overlay masks on the source frame or measure area in pixels. It also means a larger array per object, which matters on a small board or with high-resolution cameras. Three things are worth checking:

- **Area thresholds.** A rule such as "ignore masks under 500 pixels" now counts pixels on a different grid.
- **Array assumptions.** Code that combines `masks.data` with a resized frame may fail with a shape error, or crop the wrong region.
- **Polygons.** `masks.xy` was already in original-image coordinates, but the points can move slightly because the outline is now traced at a higher resolution.

Set `retina_masks=False` to go back. If memory is tight, my note on [memory budgets on small boards](post:memory-budgets-on-small-boards) covers what to count.

## Will a higher max_det change your results?

On ordinary scenes with well under 300 objects, the cap was never reached. Where it can show up is with crowds, aerial images, shelves of products, or a very low confidence threshold. In those cases you may now see more boxes than before, and counts built on them can move. The cap is separate from the overlap filtering described in [IoU and non-maximum suppression](post:iou-and-nms-explained).

Validation stays at 300 by default, so your mAP numbers should not move because of this setting. That also means validation and prediction now use different limits unless you pass one value to both.

## What to do now

1. Check which version you run with `yolo version`.
2. If a deployment depends on the old behaviour, either pin `ultralytics==8.4.227` for now or pass both arguments explicitly. I prefer explicit arguments, because they survive the next default change too.
3. Before re-exporting a production model, compare the output shape with the one your code expects.
4. Run a few saved clips through the old and new versions and compare counts and mask areas. [Regression tests for a vision pipeline](post:regression-tests-for-vision-pipelines) explains how to set that up.

For prediction, keeping the old behaviour looks like this:

```python
results = model.predict("frame.jpg", max_det=300, retina_masks=False)
```

## What is still unclear

I have not run a before and after comparison myself, so I am not giving speed or memory figures. The cost of full-size masks depends on your image size and the number of objects, so measure it on your own footage.

Documentation can also lag behind a release. If a docs page still shows 300 or `False` as the default, trust the release notes and the configuration file in the version you actually have installed. The pull request also mentions a limit in the Flutter Android pose decoder that needs a new plugin release, so check that project if you use it.

Releases from this package come often, so read the notes for any newer version before you upgrade.
