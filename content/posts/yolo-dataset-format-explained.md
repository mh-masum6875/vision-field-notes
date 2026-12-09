---
title: "YOLO Dataset Format: Labels, data.yaml and Common Mistakes"
description: "The YOLO dataset format in full: label files, normalised boxes, folder layout and data.yaml, plus the mistakes that quietly ruin training and a script to catch them."
category: "Datasets and Training"
date: 2026-11-29
updated: 2026-12-08
tags: [yolo, datasets, labels, annotation, training]
---

The YOLO dataset format is short enough to describe in a paragraph, and that is the problem. Because it is only text files and folders, nothing stops you from writing it slightly wrong, and a slightly wrong dataset often still trains. You get a model that is worse than it should be and no error to explain why.

This article describes the format exactly, then lists the mistakes I see most often, with a small script that catches them before you spend GPU hours.

## One text file per image

Each image has a label file with the same name and a `.txt` extension. Each line in that file is one object:

```
class x_center y_center width height
```

For example:

```
0 0.481 0.634 0.210 0.452
2 0.127 0.300 0.080 0.115
```

The rules:

- `class` is an integer index, starting at 0.
- The four box values are **normalised**: divided by the image size so they fall between 0 and 1. Divide `x_center` and `width` by the image width, and `y_center` and `height` by the image height.
- The position is the **centre** of the box, not the top-left corner.
- Values are separated by whitespace.
- An image with no objects needs no label file at all. It is then used as a background image.

![An image with one box. The box centre is marked with x_center and y_center measured from the top-left corner, and width and height span the box. Below it, the label line reads: class, x_center, y_center, width, height, all divided by the image size.](img:yolo-dataset-format-explained-box.png "The four numbers describe the box centre and size as fractions of the image, so the same label stays valid when the image is resized.")

Normalising is what lets the trainer resize images freely. It is also the source of the most common mistake, covered below.

One detail from the Ultralytics documentation that is easy to miss: coordinates refer to the image as a viewer displays it, with its EXIF orientation applied. Phone photos are often stored sideways with a rotation flag. If your labelling tool ignored that flag and your trainer respects it, every box on those images is in the wrong place.

## Folder layout

Keep images and labels in two parallel folders with the same structure inside:

```
dataset/
  images/
    train/
      cam1_0001.jpg
    val/
      cam1_0900.jpg
  labels/
    train/
      cam1_0001.txt
    val/
      cam1_0900.txt
```

The trainer finds the label for an image by taking the image path, swapping `images` for `labels`, and changing the extension to `.txt`. So for the `labels` tree to be found, the folder really does have to be called `images`, the two trees have to match, and the file names have to be identical apart from the extension. Putting the `.txt` files next to the images can cause labels to be missed.

## The data.yaml file

One YAML file tells the trainer where everything is and what the classes are called:

```yaml
path: /data/helmets      # dataset root
train: images/train      # relative to path
val: images/val
test: images/test        # optional

names:
  0: person
  1: helmet
  2: vest
```

`train`, `val` and `test` can each be a folder, a list of folders, or a text file with one image path per line. The text-file form is useful when you want to define splits without moving files, which matters for video data where frames from one clip must stay on one side of the split ([Train/Validation Split for Video Frames: Avoid Data Leakage](post:train-val-test-split-video-frames)).

The order of `names` defines what each class index means. Index 1 in every label file is whatever `names` says index 1 is. Nothing else connects the two.

## Segmentation uses the same idea

For instance segmentation, each line is a class index followed by a polygon:

```
class x1 y1 x2 y2 x3 y3 ...
```

The points are normalised in the same way, each object needs at least three points, and lines can have different lengths. A segmentation dataset needs a polygon for every object. You cannot mix box-only lines into it.

## Mistakes that still train

These are ordered roughly by how often I meet them.

**Pixel coordinates instead of normalised ones.** A line like `0 320 240 100 80` is a box in pixels. Depending on the tool and version, such labels are rejected, clipped, or dropped with a warning that scrolls past. If your box count at the start of training is lower than your label count, look here first.

**Corner format instead of centre format.** Exporting `x_min y_min width height` (the COCO convention) into a YOLO file gives numbers that are all between 0 and 1 and look fine. Every box is shifted up and to the left by half its size. The model learns something, which makes this hard to notice. Draw the labels on a few images before training. It takes two minutes.

**Class indices that do not match `names`.** This happens after merging two datasets, deleting a class, or re-exporting from a labelling tool that renumbered the classes alphabetically. Training runs normally and the model confidently calls helmets "vest". Count objects per class index and compare with what you expect.

**An index outside the list.** Three names and a label with class 3. Zero-based indexing means the valid values are 0, 1 and 2.

**Labels without images, images without labels.** A renamed file or a different extension case breaks the pairing. An image whose label is not found is silently treated as background, which teaches the model that those objects are not objects.

**Duplicate lines.** Some export paths write the same box twice. Ultralytics removes exact duplicates with a warning, but a loader that keeps them skews the loss towards those objects.

**Boxes that cross the image edge.** A centre near the edge with a large width describes a box partly outside the image. Clip boxes to the image when you export.

**Encoding and whitespace.** I have fixed several import bugs of this kind in open-source dataset tools, and they follow a pattern. Class names with non-ASCII characters break on Windows when a file is read with the system default encoding instead of UTF-8. A blank line at the end of a label file, or tabs instead of single spaces, crashes a parser that expected exactly one space. Save every file as UTF-8, and if you write your own reader, split on any whitespace and skip empty lines.

For label problems that are about judgement instead of format, such as loose boxes and inconsistent rules, see [Annotation Mistakes That Quietly Ruin Your Model](post:annotation-mistakes-that-hurt-models).

## A script to check a dataset

This checks the detection format for the mistakes above. It reads the layout shown earlier, uses only the standard library, and prints every problem with the file and line number.

```python
from pathlib import Path
import sys

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def check(root, num_classes):
    root = Path(root)
    problems = []
    images = [p for p in (root / "images").rglob("*") if p.suffix.lower() in IMAGE_EXTS]
    if not images:
        problems.append(f"no images found under {root / 'images'}")
    for img in images:
        label = root / "labels" / img.relative_to(root / "images").with_suffix(".txt")
        if not label.exists():
            continue  # no file means a background image
        seen = set()
        for n, line in enumerate(label.read_text(encoding="utf-8").splitlines(), 1):
            parts = line.split()
            if not parts:
                continue  # blank line
            where = f"{label}:{n}"
            if len(parts) != 5:
                problems.append(f"{where} has {len(parts)} fields, expected 5")
                continue
            try:
                cls = int(parts[0])
                x, y, w, h = map(float, parts[1:])
            except ValueError:
                problems.append(f"{where} has a value that is not a number")
                continue
            if not 0 <= cls < num_classes:
                problems.append(f"{where} class {cls} is outside 0..{num_classes - 1}")
            if not all(0 <= v <= 1 for v in (x, y, w, h)):
                problems.append(f"{where} has a value outside 0..1")
            elif w <= 0 or h <= 0:
                problems.append(f"{where} has zero width or height")
            elif x - w / 2 < -1e-6 or x + w / 2 > 1 + 1e-6 or y - h / 2 < -1e-6 or y + h / 2 > 1 + 1e-6:
                problems.append(f"{where} box extends outside the image")
            if tuple(parts) in seen:
                problems.append(f"{where} is a duplicate line")
            seen.add(tuple(parts))
    stems = {p.relative_to(root / "images").with_suffix("") for p in images}
    orphans = [
        p for p in (root / "labels").rglob("*.txt")
        if p.relative_to(root / "labels").with_suffix("") not in stems
    ]
    for p in orphans:
        problems.append(f"{p} has no matching image")
    return len(images), problems


if __name__ == "__main__":
    count, problems = check(sys.argv[1], int(sys.argv[2]))
    print(f"{count} images checked, {len(problems)} problems")
    for p in problems:
        print(p)
```

Run it with the dataset folder and the number of classes:

```
python check_labels.py /data/helmets 3
```

A script cannot tell you that a box is in the wrong place or carries the wrong class. For that, draw the labels on a random sample of images and look at them. Do both before every training run on a new or re-exported dataset.

## Checklist

- One `.txt` per image, same name, in a parallel `labels` folder.
- Each line: class index, then centre x, centre y, width, height, all between 0 and 1.
- Class indices start at 0 and match the order of `names`.
- No label file for images without objects.
- Files saved as UTF-8.
- Run a format check, then look at drawn labels, before training.

Next steps: train on the result with [Train YOLO on a Custom Dataset: A Step-by-Step Guide](post:train-yolo-on-a-custom-dataset), and estimate how much data you need in [How Many Images Do You Need to Train a Detector?](post:how-many-images-do-you-need).

Primary reference: the [Ultralytics detection dataset format](https://docs.ultralytics.com/datasets/detect/).
