---
title: "Supervision 0.33: Detection Fusion and Which Patch to Install"
description: "Supervision 0.33 adds box fusion on sv.Detections. Install 0.33.4 (14 Dec): it keeps the path traversal fix and stops more dataset data loss."
category: "Tools and Workflow"
date: 2026-12-10
updated: 2026-12-17
tags: [news, supervision, roboflow, python, video-analytics]
retired: true
---

If you use Roboflow's `supervision` library, upgrade to 0.33.2, released on 10 December 2026. The 0.33 line arrived in three steps: 0.33.0 on 6 December added detection fusion and a few new tools, 0.33.1 on 9 December stopped video writing from silently producing broken files, and 0.33.2 closed a path traversal bug in classification export. There are no breaking changes in the usual sense, but a handful of calls that used to pass quietly now raise errors, so read the list below before you bump the version in a production pipeline.

**Update, 14 December 2026.** [Supervision 0.33.3](https://github.com/roboflow/supervision/releases/tag/0.33.3) came out on 13 December. Install it instead of 0.33.2. It is a patch release, and the release notes say nothing was removed or deprecated, but a few outputs change. See [what 0.33.3 changes](#what-0333-changes).

**Update, 15 December 2026.** [Supervision 0.33.4](https://github.com/roboflow/supervision/releases/tag/0.33.4) was published on 14 December (UTC). Install it instead of 0.33.3, especially if you export datasets. The release notes list no removals or deprecations, but some calls that used to finish now raise an error. See [what 0.33.4 changes](#what-0334-changes).

**Update, 17 December 2026.** [Supervision 0.34.0](https://github.com/roboflow/supervision/releases/tag/0.34.0) was published on 16 December (UTC). It is a minor release with new features, and the release notes say no public API was removed. It lets one `sv.Detections` carry boxes, masks and key points, and adds a way to blur or pixelate everything outside your objects (`Detections.complement` with `use_mask=True`). The project reports mask and annotator pipelines running about 2x to 29x faster on its own tests, on one Apple M4 Max, with identical output; I have not measured this myself, so check your own footage. Some wrong results are fixed, for example the fractional `slice_wh` mask offset in `sv.InferenceSlicer`. Several old behaviours now warn and will change in 0.37.0: Pillow tiles, boolean slice sizes and boolean row indexing. Run your tests with warnings turned on before you upgrade from 0.33.4.

*Last checked 17 December 2026.*

All details here come from the [official GitHub release notes](https://github.com/roboflow/supervision/releases), the [supervision changelog](https://supervision.roboflow.com/latest/changelog/) and the [PyPI page](https://pypi.org/project/supervision/). I have not benchmarked anything in this release myself.

## What is new in 0.33.0

**Detection fusion.** Weighted Box Fusion now works directly on `sv.Detections`. You pass one set of detections per model, or per augmentation pass, to `sv.Detections.fuse`, and you get back merged boxes with averaged confidence. It works for normal boxes, oriented boxes and masks. If your detections are already in one object, `with_fusion` takes a `sources` array and the number of models instead. You can weight each source and ask for the groups, so you can see which input rows ended up in each fused box.

This matters if you combine two detectors, or if you run test-time augmentation and want to merge the passes yourself. Before this, most people pulled in a separate package for WBF and converted boxes back and forth. RF-DETR also added test-time augmentation a few days earlier, which I covered in [the RF-DETR 1.13 post](post:rf-detr-1-13-release-test-time-augmentation).

**Faster parsing of Inference results.** With `compact_masks=True`, `sv.Detections.from_inference` resizes small masks without first decoding a full-image mask. The release notes report a 2.7x to 37x speed-up on a 20-mask test, larger for 4K images. That is their measurement on one machine, so treat it as a direction rather than a promise.

**Other additions.** `sv.LabelMapAnnotator` colours semantic segmentation maps, and `from_semantic_segmentation(..., split_components=True)` gives one detection per connected patch. `sv.joint_angles` and `sv.JointAngleAnnotator` measure and draw angles from key points, which is handy for pose work. `sv.DetectionDataset.empty()` lets you build a dataset one image at a time as predictions arrive.

## What 0.33.1 and 0.33.2 fixed

**Video writing (0.33.1).** `sv.VideoSink` used to drop frames of the wrong size with only a log warning. If your callback cropped or resized frames, you could end up with an empty video file and no error. It now raises `ValueError`. `sv.process_video` also refuses to write over its own input file. Both changes turn silent data loss into a clear failure, which is what you want in a batch job.

**Classification export (0.33.2).** A class name such as `../escaped` let `as_folder_structure` write images outside the export folder. This is the security fix in the release. If your class names come from user input or from a dataset you did not make, this is the reason to upgrade now.

**Line zones and metrics (0.33.2).** Per-class counts from `sv.LineZone` used NumPy integers as keys, so `json.dumps` failed on them. They are plain `int` now. Fractional tracker IDs no longer cause false crossings. Precision, recall, F1 and mean average recall no longer crash on an image where the model found nothing; those targets now count as missed. If you log counts from a [line-crossing counter](post:people-counting-line-crossing) to JSON, you can drop the conversion code.

## What 0.33.3 changes

According to the release notes, these are the changes most likely to matter in a video or dataset pipeline:

- **JSON logging.** `sv.JSONSink` failed on NumPy dictionary keys, such as per-class counts built with `np.unique`. It failed on close, which left a truncated file and lost the buffered rows.
- **Labels.** With `smart_position=True`, labels are now pushed apart only within the frame.
- **Mask edge distance.** `sv.filter_segments_by_distance(mode="edge")` now measures the exact distance, so a segment near your threshold can be kept or dropped differently.
- **VLM masks.** Polygon masks from Florence-2 and Gemini 3.6 and 3.7 are rounded to the nearest pixel, so they can move by up to one pixel.
- **Dataset export.** Class IDs are checked before any image is copied. A COCO mask that is only one pixel thick is written with `iscrowd=1`, and `as_yolo` skips those by default, so a COCO to YOLO conversion drops them.

The migration guide in the [release notes](https://github.com/roboflow/supervision/releases/tag/0.33.3) has the full list, including inputs that now raise errors.

## What 0.33.4 changes

This patch is about datasets that were silently lost or mislabelled. According to the release notes:

- **Classification export.** `as_folder_structure` now checks every destination before writing. Exporting back into the same folder after swapping labels used to overwrite one image with another. Now it raises `ValueError`. Two class names that map to one folder also raise.
- **Detection and key point export.** The image exports (YOLO, COCO, Pascal VOC and others) raise instead of overwriting a source image through a link.
- **Pascal VOC loading.** Labels now load when the image and XML names differ only in case. One XML file that would label two images, such as `frame.jpg` and `frame.png`, raises.
- **COCO loading.** Duplicate image or category IDs raise instead of putting boxes on the wrong image or class.
- **Depth lookups.** `sv.DepthMap.value_at` with `resolution_wh` can return a neighbouring pixel's value compared with 0.33.3 near a scaled pixel boundary.

The simplest way to avoid the export errors is to export into a fresh, empty folder. If a load now fails, fix the duplicate IDs or file names in the dataset. It is also worth checking any [dataset version](post:versioning-datasets-and-models) you exported in place with an older release.

## What can break when you upgrade

The project says no API was removed in a breaking way, but these changes can make old code fail or behave differently:

- **Class names with slashes.** Classification export now rejects names that are not a single folder name, including nested names like `animals/cat` that used to create subfolders. Rename those classes first.
- **`sv.mask_non_max_merge`.** Passing `mask_dimension`, or passing `overlap_metric` by position, now raises `TypeError`. Pass `overlap_metric` by keyword.
- **`sv.DetectionDataset` with a dict of images.** This was deprecated in 0.30.0 and now raises. Save the images and pass a list of paths.
- **`sv.OverlapFilter.NONE`.** It still works, but its string value is now `"keep_all"`. Code that stores or compares the string should compare the enum member instead.
- **Oriented boxes from Inference.** For valid native oriented-box responses, `xyxy` is now the axis-aligned bounds of the rotated box, so the numbers change.
- **`sv.DetectionsSmoother`.** `length` must be an integer of at least 1. `length=0` used to drop every detection without warning.
- **`sv.KeyPoints` slices** are copies now, so editing a slice no longer changes the original.
- **`sv.TraceAnnotator`** skips every negative tracker ID, not only `-1`.

Some imports from internal modules, such as `supervision.detection.utils.iou_and_nms`, are deprecated and scheduled for removal in 0.36.0. Top-level `sv.` names still work, so the simplest fix is to import from `supervision` directly.

## What I would do now

1. Pin the version you have, then run your tests against 0.33.4 in a separate environment: `pip install -U "supervision==0.33.4"`.
2. Search your code for `mask_non_max_merge`, `DetectionsSmoother`, `OverlapFilter` and `as_folder_structure`. Those are the most likely places to break.
3. If you write video with `VideoSink`, check that every frame you write matches the size you gave in `VideoInfo`. An error there now stops the job.
4. If you track objects and count them, rerun a short clip and compare counts with the old version. The tracker ID fix should only remove false crossings, but it is worth confirming on your own footage. My notes on [tracker ID switches and double counting](post:tracker-id-switches-and-double-counting) cover how to check that.

## What is still unclear

The release notes do not say whether the export bug has a CVE or how long it existed, so I cannot say which older versions are affected. The fusion speed and accuracy on real ensembles are not reported, only the parsing speed. And the deprecations aimed at 0.36.0 do not have a date yet. If you depend on any of the deprecated paths, watch the changelog rather than waiting for a removal to break your build.
