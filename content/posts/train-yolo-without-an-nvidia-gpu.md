---
title: "Train YOLO Without an NVIDIA GPU: Mac, AMD, Kaggle or CPU"
description: "How to train YOLO without an NVIDIA graphics card: Apple Silicon with device=mps, AMD with ROCm on Linux, free Kaggle notebooks, or a CPU for small tests."
category: "Datasets and Training"
date: 2026-12-07
updated: 2026-12-08
tags: [yolo, training, apple-silicon, amd, kaggle]
---

You can train a YOLO model without an NVIDIA card. The options are an Apple Silicon Mac, a supported AMD GPU on Linux, a free cloud notebook, or your CPU for very small jobs. Which one makes sense depends on how much data you have and how long you can wait.

The commands below follow the [Ultralytics training documentation](https://docs.ultralytics.com/modes/train/), read on 7 December 2026. I have not timed these options against each other, so you will find no speed claims here.

![Decision diagram: Apple Silicon Mac uses device=mps, an AMD card on Linux uses ROCm with device=0, no suitable GPU means a Kaggle or Colab notebook, and a dataset check can run on the CPU.](img:train-yolo-without-nvidia-options.png "Four routes, depending on what you have.")

## Apple Silicon Mac

Pass `mps` as the device:

```bash
yolo detect train data=data.yaml model=yolo26n.pt epochs=100 imgsz=640 device=mps
```

Or in Python:

```python
from ultralytics import YOLO

model = YOLO("yolo26n.pt")
model.train(data="data.yaml", epochs=100, imgsz=640, device="mps")
```

If you leave `device` out, Ultralytics uses an NVIDIA-style GPU when it finds one and the CPU otherwise, so set `mps` yourself. Start with a short run of a few epochs. If it runs out of memory, lower `batch`.

## AMD GPU

AMD cards run through ROCm. The [Ultralytics AMD guide](https://docs.ultralytics.com/integrations/amd/) targets 64-bit Linux with the `amdgpu` driver. Native Windows with DirectML is listed as not supported. Check AMD's compatibility list for your exact card before you spend an evening on it.

Install the ROCm build of PyTorch as that guide describes, then install Ultralytics. One detail catches people: there is no `rocm` device. You still write `device=0`:

```bash
yolo detect train data=data.yaml model=yolo26n.pt epochs=100 imgsz=640 device=0
```

To check the install, `torch.cuda.is_available()` should return `True` and `torch.version.hip` should not be `None`. If training gives NaN losses or zero mAP, the guide suggests `amp=False`.

## Kaggle notebooks

Kaggle gives free notebooks with a GPU. In the notebook settings, turn on Internet and choose a GPU accelerator, then:

```python
!pip install ultralytics

from ultralytics import YOLO
model = YOLO("yolo26n.pt")
model.train(data="/kaggle/input/your-dataset/data.yaml", epochs=100, imgsz=640)
```

The [Ultralytics Kaggle guide](https://docs.ultralytics.com/integrations/kaggle/) states up to 30 GPU hours a week and 12 hours per session. Those limits belong to Kaggle and can change, so check your account page. Outputs written to the working directory are limited in size, so download `best.pt` when the run ends.

Google Colab is the other common choice. I cover its limits and how to avoid losing work in [training on Google Colab](post:train-on-google-colab).

## CPU only

```bash
yolo detect train data=data.yaml model=yolo26n.pt epochs=5 imgsz=640 device=cpu
```

Use this to check that your dataset loads and the labels are right. A full run on a few thousand images will usually take far too long to be practical. Time one epoch and multiply before you commit.

## If a run stops halfway

```bash
yolo train resume model=runs/detect/train/weights/last.pt
```

A checkpoint is written at the end of each epoch, so at least one epoch must have finished. On free notebooks, save `last.pt` somewhere that survives the session.

## Which one to pick

| Situation | Try first |
|---|---|
| A few hundred images, learning | Kaggle or Colab |
| You own an Apple Silicon Mac and are not in a hurry | `device=mps` |
| Linux PC with a supported AMD card | ROCm |
| Large dataset or repeated training | A rented GPU, see [cloud GPUs compared](post:cloud-gpus-for-training-compared) |

Before any of these, check the data itself. A badly split or badly labelled dataset wastes free hours and paid ones alike. See [the YOLO dataset format](post:yolo-dataset-format-explained) and [splitting video frames without leakage](post:train-val-test-split-video-frames).
