---
title: "Train YOLO on a Custom Dataset: A Step-by-Step Guide"
description: "Train YOLO on a custom dataset with Ultralytics: folder layout, data.yaml, the training command, reading results and the first improvements to try."
category: "Datasets and Training"
date: 2026-10-24
updated: 2026-11-29
tags: [yolo, ultralytics, training, custom-dataset]
---

Training a YOLO model on your own data is a short sequence of steps: prepare images and labels, describe them in a config file, run training, and read the results. The code is small. Most of the effort and most of the mistakes are in the data.

This guide uses the Ultralytics Python package. Check the current licence before using the models commercially. Ultralytics models are released under AGPL-3.0, with a commercial licence available from Ultralytics. See [YOLO Licenses Explained: AGPL, GPL and Commercial Use](post:yolo-licenses-explained).

![Flow diagram of nine steps in two rows. Top row, left to right: 1 Environment, 2-3 Images plus labels, 4 Split, 5 data.yaml. An arrow goes down to the bottom row, which runs right to left: 6 Train, 7 Read results, 8 Validate plus predict, 9 Improve. A red arrow from Improve loops back up to Images plus labels.](img:train-yolo-on-a-custom-dataset-workflow.png "The steps in this guide. Training is a single step; most of the work, and the improvement loop, goes back to the images and labels.")

## Step 1: Set up the environment

Create a clean virtual environment and install the package:

```bash
python -m venv .venv
source .venv/bin/activate
pip install ultralytics
```

Training is practical only on a GPU. If your PyTorch install does not see a CUDA device, training will be very slow. Check with `python -c "import torch; print(torch.cuda.is_available())"`. For help with matching versions, see [Setting Up a Clean Python Environment for Computer Vision](post:python-environment-for-computer-vision). If you have no local GPU, see [Training on Google Colab: Limits and Workarounds](post:train-on-google-colab).

## Step 2: Lay out the dataset

The standard layout puts images and labels in parallel folders:

```
dataset/
  images/
    train/  img001.jpg ...
    val/    img500.jpg ...
  labels/
    train/  img001.txt ...
    val/    img500.txt ...
```

Ultralytics finds the label for an image by replacing `images` with `labels` in the path and changing the extension to `.txt`. Each image needs a matching text file with the same base name.

An image with no objects can have an empty label file, or no file at all. Including such background images is useful, because they teach the model what to ignore.

![Diagram with image files img001.jpg, img002.jpg and img003.jpg in dataset/images/train on the left, each with an arrow to a text file of the same name in dataset/labels/train on the right. Under the text files: a one-line label, two lines meaning two objects, and an empty file meaning a background image. A red note says a missing or misnamed text file silently means no objects in this image.](img:train-yolo-on-a-custom-dataset-folder-pairing.png "Each image is matched to its label file by name alone. If a label file is missing or misnamed, training does not fail; the image is simply treated as having no objects.")

## Step 3: Understand the label format

Each line in a label file describes one object:

```
class_id x_center y_center width height
```

All four box values are normalised to the range 0 to 1, relative to the image width and height. The class id is an integer starting at 0. For example, `0 0.5 0.5 0.2 0.3` is a class-0 box centred in the image, 20 percent of the width and 30 percent of the height.

![A warehouse frame with axes running from 0 to 1 in both directions. A worker in a hard hat and orange vest is boxed. Annotations mark the box centre at 0.257, 0.491, the width as 0.136 and the height as 0.591. Below the image the label line reads 0 0.257 0.491 0.136 0.591, with each number named: class_id, x_center, y_center, width, height.](img:train-yolo-on-a-custom-dataset-label-format.jpg "The same box written as a YOLO label. Every value is a fraction of the image size, measured from the top-left corner, so the numbers stay the same if the image is resized. Footage: Intel IoT DevKit sample videos (CC BY 4.0). Detections: YOLOv8n.")

If your annotation tool can export in YOLO format, use that. If you convert from another format, draw a few converted boxes on images and look at them. Swapped width and height or pixel values in place of normalised ones are common conversion bugs.

## Step 4: Split the data properly

Split into training and validation sets before you train. If your images come from video, split by video, camera or time period, not by random frame. Neighbouring frames are nearly identical, so a random split puts almost the same image on both sides and gives falsely high metrics. See [Train/Validation Split for Video Frames: Avoid Data Leakage](post:train-val-test-split-video-frames).

A held-out test set, never touched during tuning, gives you an honest final number. If data is limited, at least keep validation clean.

## Step 5: Write data.yaml

This file tells Ultralytics where the data is and what the classes are:

```yaml
path: /path/to/dataset
train: images/train
val: images/val
names:
  0: helmet
  1: vest
```

The `path` is the dataset root, `train` and `val` are relative to it, and `names` maps class ids to names. The ids must match the numbers used in your label files. For the full format and a script that checks a dataset for the usual errors, see [YOLO Dataset Format Explained: Labels, data.yaml and Common Mistakes](post:yolo-dataset-format-explained).

## Step 6: Run training

Start from a pretrained checkpoint rather than from scratch. Pretrained weights usually give a much better result with limited data:

```python
from ultralytics import YOLO

model = YOLO("yolo26n.pt")
results = model.train(
    data="data.yaml",
    epochs=100,
    imgsz=640,
    batch=16,
)
```

Choose the model size based on your hardware and accuracy needs. See [Nano, Small, Medium: How to Choose a YOLO Model Size](post:choosing-yolo-model-size). A small model is a sensible first run because it trains quickly and gives you a baseline.

Notes on common arguments:

- `epochs`: how many passes over the data. Ultralytics also has a `patience` setting that stops training early when validation stops improving. Check the docs for your version.
- `imgsz`: training image size. Larger sizes help small objects but cost time and memory.
- `batch`: if you run out of GPU memory, lower it.
- `device`: select the GPU explicitly if needed.

Each run saves into a folder under `runs/detect/`, containing weights, plots and a results file.

## Step 7: Read the results

Open the run folder. The important files:

- `weights/best.pt` and `weights/last.pt`: the best checkpoint by validation fitness and the final one.
- `results.png` and `results.csv`: loss and metric curves per epoch.
- The confusion matrix, which shows which classes are mixed up.
- Precision-recall and F1 curves, which help you pick a confidence threshold.
- Sample validation images with predictions drawn.

How to read them:

- Training and validation loss should both fall. If training loss keeps falling while validation loss rises, the model is memorising. See [How to Spot Overfitting in Object Detection](post:spotting-overfitting-in-detection).
- Precision measures how many detections were correct. Recall measures how many real objects were found. mAP summarises both across thresholds. See [mAP, Precision and Recall: How to Read Detection Results](post:map-precision-recall-explained).
- Look at per-class results, not only the average. A good average can hide a class that fails.
- Look at the actual predictions. Numbers do not tell you what kind of mistakes the model makes.

## Step 8: Validate and predict

Check the model on the validation set, then try it on real images or video:

```python
model = YOLO("runs/detect/train/weights/best.pt")
metrics = model.val()
preds = model.predict("sample.jpg", conf=0.25)
```

The run folder name may differ (`train-2`, `train-3` and so on; older versions used `train2`), so use the path printed at the end of your run. The confidence value here is a starting point, not a recommendation. Tune it per use case; see [Confidence Thresholds: Tuning a Detector to Cut False Alarms](post:confidence-threshold-tuning).

## Step 9: Improve in the right order

When results disappoint, change things in this order, because earlier items usually give bigger gains:

1. **Fix the data.** Audit labels for missing boxes, loose boxes and inconsistent classes. See [Annotation Mistakes That Quietly Ruin Your Model](post:annotation-mistakes-that-hurt-models).
2. **Add data targeted at failures.** Look at errors by class and condition and collect examples that fix them.
3. **Check class balance and small objects.** See [Class Imbalance and Small Objects: Practical Fixes](post:class-imbalance-and-small-objects).
4. **Adjust augmentation** to match the real camera. See [Data Augmentation for Object Detection: What Helps and What Hurts](post:data-augmentation-for-detection).
5. **Increase image size or model size** if your hardware allows.
6. **Train longer** only if validation is still improving.

Change one thing at a time and keep notes of each run's settings and results, so you know what helped.

## Common mistakes

- Class ids in labels that do not match `names` in data.yaml.
- Label files missing or in the wrong folder, so images silently have no objects.
- Evaluating on data that overlaps with training.
- Judging only by the training curve and ignoring validation.
- Changing several settings at once.
- Testing only on the validation set and never on fresh footage from the target camera.

## Checklist

- Environment installed and GPU visible to PyTorch.
- Images and labels in parallel folders with matching names.
- Labels in normalised YOLO format, drawn and checked by eye.
- Split by video, camera or time, not by random frame.
- data.yaml paths and class ids verified.
- First run from pretrained weights with a small model.
- Results read per class, with predictions inspected.
- Improvements made in order: data first, settings later.

Next steps: learn to read the metrics in [mAP, Precision and Recall: How to Read Detection Results](post:map-precision-recall-explained) and understand why starting from pretrained weights works in [Fine-Tuning YOLO: Transfer Learning Explained](post:fine-tuning-yolo-transfer-learning).

Primary reference: the [Ultralytics training documentation](https://docs.ultralytics.com/modes/train/).
