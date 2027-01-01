---
title: "YOLO Object Detection in Python: A Beginner Tutorial"
description: "Run YOLO object detection in Python with Ultralytics: install, load yolo11n.pt, detect on images, video and webcam, read boxes, filter people, fix common errors."
category: "YOLO and Detection Basics"
date: 2026-12-10
tags: [yolo, ultralytics, python, beginner, object-detection, yolo11]
---

If you have never run an object detector, the shortest route is a pretrained YOLO model and about ten lines of Python. This tutorial takes you from an empty folder to detections on an image, a video file and a webcam, then shows how to read the results, keep only people, and fix the errors beginners usually hit.

If you want the idea behind the model first, read [What Is YOLO? Object Detection Explained Without the Math](post:what-is-yolo). Otherwise, let's run something.

## Install

Make a clean environment first so the packages do not fight with other projects. [Setting Up a Clean Python Environment for Computer Vision](post:python-environment-for-computer-vision) covers that. Then:

```bash
pip install ultralytics
```

This also pulls in PyTorch and OpenCV. It can take a few minutes the first time.

## Load a pretrained model

```python
from ultralytics import YOLO

model = YOLO("yolo11n.pt")
```

The first call downloads the weights if they are not already on disk. `yolo11n.pt` is the nano model: the smallest and fastest, trained on the 80 COCO classes (person, car, dog and so on). It is the right size for learning and for a CPU. When you need more accuracy later, see [Nano, Small, Medium: How to Choose a YOLO Model Size](post:choosing-yolo-model-size). Newer generations exist too, and [YOLO11 vs YOLO26: What Actually Changed and Whether to Switch](post:yolo11-vs-yolo26-what-changed) explains whether moving is worth it. The code below works the same way with either.

## Detect on an image

```python
results = model("street.jpg")
```

Calling the model like a function runs prediction and returns a list with one `Results` object per image. `model.predict("street.jpg")` does the same thing, and I use it when I want to pass several arguments because it reads clearly.

To see the result:

```python
result = results[0]
result.show()                 # opens a window
result.save(filename="out.jpg")  # writes the annotated image
```

## Read the results

The detections live in `result.boxes`:

```python
result = results[0]

for box in result.boxes:
    x1, y1, x2, y2 = box.xyxy[0].tolist()   # pixel corners
    conf = float(box.conf[0])               # confidence, 0 to 1
    cls_id = int(box.cls[0])                # class id
    name = result.names[cls_id]             # id to name
    print(f"{name} {conf:.2f} at ({x1:.0f}, {y1:.0f}, {x2:.0f}, {y2:.0f})")
```

You can also take the whole batch at once:

```python
boxes = result.boxes.xyxy   # tensor, one row per detection
confs = result.boxes.conf
classes = result.boxes.cls
```

Three things to remember:

- `xyxy` is top-left and bottom-right corners in pixels of the original image.
- `conf` is a score, not a true probability. [Why a Detector's Confidence Is Not a Probability](post:detector-confidence-is-not-a-probability) explains why that matters once you start setting thresholds.
- `cls` is a number. The mapping from number to name is in `result.names`, a dictionary such as `{0: 'person', 1: 'bicycle', ...}`.

## Draw and save your own output

`result.plot()` returns the image with boxes and labels drawn on it, as a BGR NumPy array that OpenCV understands:

```python
import cv2

annotated = result.plot()
cv2.imwrite("annotated.jpg", annotated)
```

If you would rather draw it yourself, use the `xyxy` values with `cv2.rectangle` and `cv2.putText`. For the OpenCV side, see [OpenCV Essentials Every Computer Vision Engineer Needs](post:opencv-essentials-for-cv-engineers).

## Run on a video file

For video, pass `stream=True`:

```python
results = model("traffic.mp4", stream=True)

for result in results:
    frame = result.plot()
    cv2.imshow("detections", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cv2.destroyAllWindows()
```

With `stream=True` you get a generator and the frames are processed one at a time. Without it, Ultralytics collects the results for the whole video in memory, which is a problem for a long file. If you only want an output file and no window, pass `save=True` to `model.predict` and the annotated video is written to a `runs/detect/predict` folder.

## Run on a webcam

The source `0` means the first camera on the machine:

```python
results = model(source=0, stream=True)

for result in results:
    cv2.imshow("webcam", result.plot())
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cv2.destroyAllWindows()
```

An IP camera works the same way with an RTSP URL as the source, but streams drop and stall more than files do. Read [Reading RTSP Streams with OpenCV and FFmpeg](post:read-rtsp-streams-with-opencv) before you point this at a real camera.

## Keep only people

COCO class 0 is person, so:

```python
results = model.predict("street.jpg", classes=[0])
```

`classes` takes a list of ids, so `classes=[0, 2]` would keep people and cars if you check the ids in `model.names` first. This is the simplest way to build something like a people counter, which is the next step in [How to Count People with YOLO and OpenCV: A Beginner Walkthrough](post:count-people-with-yolo-and-opencv-beginner-guide).

## Confidence and image size

Two arguments change the results more than anything else:

```python
results = model.predict("street.jpg", conf=0.4, imgsz=640)
```

- `conf` is the minimum confidence to keep a detection. The default is 0.25. Raising it removes weak detections and false alarms but may also drop real objects. [Confidence Thresholds: Tuning a Detector to Cut False Alarms](post:confidence-threshold-tuning) shows how to pick a value from your own footage instead of guessing.
- `imgsz` is the size the image is resized to before the model sees it. Larger values help with small or distant objects but cost speed. [Input Resolution or Model Size: Which to Increase for Small Objects](post:input-resolution-or-model-size) walks through that trade-off.

The overlap filter that removes duplicate boxes is also adjustable. If you see two boxes on one object, read [IoU and Non-Maximum Suppression, Explained with Examples](post:iou-and-nms-explained).

## Common beginner errors

**Nothing is detected.** Check the path first. A wrong filename for an image gives a clear error, but a wrong video path can just produce nothing. Use an absolute path while testing, and remember Windows paths need forward slashes or a raw string, such as `r"C:\videos\traffic.mp4"`. Then check that your `classes` filter is not excluding what you want, and that `conf` is not too high.

**It is slow.** By default Ultralytics uses a GPU if PyTorch can see one, and falls back to the CPU otherwise. If you installed a CPU-only build of PyTorch you will be on the CPU even with a GPU in the machine. You can force the choice with `device="cpu"` or `device=0`. To check what PyTorch sees:

```python
import torch
print(torch.cuda.is_available())
```

If that prints `False` on a machine with an NVIDIA card, the usual cause is the wrong PyTorch build, and the fix is installing the CUDA build that matches your driver, following the instructions on the PyTorch site.

**Wrong or missing class names.** Names come from the model, not from your code. A model you trained yourself carries your own class list, so `result.names` will show your classes, not the 80 COCO ones. The ids are only meaningful for the model that produced them.

**The window does not close or freezes.** `cv2.imshow` needs a `cv2.waitKey` call to refresh. Without it the window shows nothing. Over SSH or in a notebook there is no display, so save frames with `cv2.imwrite` instead.

**Out of memory on a long video.** You forgot `stream=True`.

## Where to go next

1. Compare model sizes on your own footage and measure speed properly. [Measuring FPS and Latency Correctly](post:measuring-fps-and-latency-correctly) shows how.
2. Train the model on your own objects with [Train YOLO on a Custom Dataset: A Step-by-Step Guide](post:train-yolo-on-a-custom-dataset).
3. Export to ONNX for deployment with [Export YOLO to ONNX and Run It with ONNX Runtime](post:export-yolo-to-onnx).
4. Add tracking so objects keep an identity between frames: [Object Tracking Explained: SORT, ByteTrack and Friends](post:object-tracking-bytetrack-explained).

## Try it without installing anything

There is a free demo you can run in the browser at [mhmasum.dev/cv-test-bench](https://mhmasum.dev/cv-test-bench/). I also post short walkthroughs on the [Easiest Tech YouTube channel](https://www.youtube.com/@easiesttech6875).

Running on the CPU when you expected the GPU? See [YOLO not using the GPU](post:yolo-not-using-gpu).

## Related reading

- [YOLO11 n vs s vs m vs l: Accuracy Measured on All of COCO val](post:yolo11-n-s-m-l-coco-accuracy-compared)
