---
title: "Train YOLO Without an NVIDIA GPU: Mac, AMD, Kaggle or CPU"
description: "How to train YOLO without an NVIDIA graphics card: Apple Silicon with device=mps, AMD with ROCm on Linux, free Kaggle and Colab notebooks with their limits, Intel, or a CPU for small tests."
category: "Datasets and Training"
date: 2026-12-07
updated: 2026-12-23
tags: [yolo, training, apple-silicon, amd, kaggle]
---

You can train a YOLO model without an NVIDIA card. The options are an Apple Silicon Mac, a supported AMD GPU on Linux, a free cloud notebook, or your CPU for very small jobs. Which one makes sense depends on how much data you have and how long you can wait.

The commands below follow the [Ultralytics training documentation](https://docs.ultralytics.com/modes/train/) and the Ultralytics integration guides linked in each section. I have not timed these options against each other, so you will find no speed claims here.

![Decision diagram: Apple Silicon Mac uses device=mps, an AMD card on Linux uses ROCm with device=0, no suitable GPU means a Kaggle or Colab notebook, and a dataset check can run on the CPU.](img:train-yolo-without-nvidia-options.png "Four routes, depending on what you have.")

## How Ultralytics picks a device

Per the training docs, if you pass no `device`, training uses the first available CUDA GPU and falls back to the CPU. The accepted values include CUDA IDs (`0` or `[0, 1]`), `'cpu'`, `'mps'` for Apple Silicon, and `'xpu:0'` for Intel. So on a Mac or an AMD card you have to say what you want. Two settings also matter on small machines: `batch` defaults to 16 and `workers` defaults to 8. If your data loader gives trouble, `workers=0` loads data in the main process.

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

MPS is not selected automatically, so set it yourself. Start with a short run of a few epochs. If it runs out of memory, lower `batch`.

Two details from the [training tips guide](https://docs.ultralytics.com/guides/model-training-tips/) are worth knowing. On CPU and Apple silicon, AutoBatch does not size the batch for you: it warns and falls back to `batch=16`, so choose a value yourself. Mixed precision (AMP) is also skipped on CPU and Apple silicon. If you see an "operation not implemented for MPS" error, PyTorch's general advice is the `PYTORCH_ENABLE_MPS_FALLBACK=1` environment variable, which runs unsupported operations on the CPU. That comes from PyTorch-level guides such as [Hugging Face's Apple Silicon page](https://huggingface.co/docs/transformers/main/perf_train_special), not from Ultralytics, and I did not confirm the Ultralytics docs mention it.

## AMD GPU

AMD cards run through ROCm. The [Ultralytics AMD guide](https://docs.ultralytics.com/integrations/amd/) targets Linux x86_64 with the `amdgpu` driver installed. It states that native Windows is not supported and that WSL2 has not been validated. DirectML is listed as having no training or prediction backend in the package. Check AMD's compatibility list for your exact card before you spend an evening on it.

Install the ROCm build of PyTorch from AMD's wheel index as that guide describes, then install Ultralytics. One detail catches people: there is no `rocm` device. You still write `device=0`:

```bash
yolo detect train data=data.yaml model=yolo26n.pt epochs=100 imgsz=640 device=0
```

To check the install:

- `torch.cuda.is_available()` should return `True`.
- `torch.version.hip` should not be `None`, which tells you it is a ROCm build and not a CPU or CUDA build.
- If `is_available()` returns `False`, the guide suggests confirming your GPU is in AMD's compatibility matrix and that your user can access `/dev/kfd` and `/dev/dri`, usually through the `video` and `render` groups.

If training gives NaN losses or zero mAP, the guide suggests `amp=False`.

## Intel

The training docs list `xpu:0` as a device, and the [Ultralytics OpenVINO guide](https://docs.ultralytics.com/integrations/openvino/) says that for a `.pt` model `device="xpu"` selects PyTorch's Intel GPU backend. That page gives no training walkthrough, so I cannot give you a verified recipe or tell you which Intel GPUs work. If you only want fast inference on an Intel CPU, that is a different job: export the model, as in [CPU-only inference with OpenVINO and ONNX Runtime](post:cpu-only-inference-openvino-onnx-runtime).

## Kaggle notebooks

The [Ultralytics Kaggle guide](https://docs.ultralytics.com/integrations/kaggle/) lists these limits:

- GPU: two NVIDIA Tesla T4 cards (selected as "GPU T4 x2").
- Weekly quota: 30 GPU hours per week.
- Session length: 12 hours; interactive sessions stop after 20 idle minutes.
- Output: up to 20 GB in `/kaggle/working`, kept as the output of a Save & Run All version.

Kaggle sets these and can change them. The weekly limit is shown when you turn the GPU on.

The steps from the guide: open Settings in the notebook editor, turn on Internet if it is off, then choose Accelerator > GPU T4 x2. Kaggle restarts the session when you change the accelerator, so do this before installing packages. If the Internet option is missing and the GPU is greyed out, verify your phone number in your Kaggle account settings and reload. Then:

```python
!pip install ultralytics

import ultralytics
ultralytics.checks()   # should name a CUDA device such as a Tesla T4

from ultralytics import YOLO
model = YOLO("yolo26n.pt")
model.train(data="/kaggle/input/your-dataset/data.yaml", epochs=100, imgsz=640)
```

By default one GPU is used. Download `best.pt` and `last.pt` when the run ends, because working files only persist as the output of a saved version.

## Google Colab

The [Ultralytics Colab guide](https://docs.ultralytics.com/integrations/google-colab/) says the free tier gives a T4 GPU when available, with about 15 GB of memory. A100, L4, H100 and G4 need a paid plan. A session lasts at most 12 hours on the free tier and stops earlier when idle, and Colab does not publish all its limits and can change them. Files under `/content` are deleted with the runtime, so only Google Drive (mounted at `/content/drive`) and files you download persist.

To enable the GPU: Runtime, then Change runtime type, choose the T4 GPU and Save. Run `%pip install -U ultralytics` in its own cell, then check `torch.cuda.is_available()`. If it prints CPU, go back to the runtime setting.

To keep results when the runtime ends, mount Drive and write runs there:

```python
from google.colab import drive
drive.mount("/content/drive")

from ultralytics import YOLO
model = YOLO("yolo26n.pt")
model.train(data="data.yaml", epochs=100, imgsz=640,
            project="/content/drive/MyDrive/yolo_runs", name="exp1")
```

More on limits and avoiding lost work in [training on Google Colab](post:train-on-google-colab).

## CPU only

```bash
yolo detect train data=data.yaml model=yolo26n.pt epochs=5 imgsz=640 device=cpu
```

Use this to check that your dataset loads and the labels are right. A full run on a few thousand images will usually take far too long to be practical. Time one epoch and multiply before you commit.

## Free options compared

| Option | Device value | Limits stated in the docs |
|---|---|---|
| Apple Silicon Mac | `mps` | AutoBatch not used (falls back to 16); no AMP |
| AMD on Linux | `0` | Linux x86_64 only; no Windows, no DirectML |
| Kaggle | default | 30 GPU h/week, 12 h session, 20 GB output |
| Colab free | default | T4, 12 h max, stops sooner when idle; `/content` is wiped |
| CPU | `cpu` | No speed limit stated, but slow in practice |

## If a run stops halfway

```bash
yolo train resume model=runs/detect/train/weights/last.pt
```

The docs describe `resume` as continuing from `last.pt`, restoring weights, optimizer state and epoch count. A checkpoint is written at the end of each epoch, so at least one epoch must have finished. A run that stopped through early stopping counts as finished, so to keep training start a new run from `best.pt`. On free notebooks, save `last.pt` somewhere that survives the session.

## Which one to pick

| Situation | Try first |
|---|---|
| A few hundred images, learning | Kaggle or Colab |
| You own an Apple Silicon Mac and are not in a hurry | `device=mps` |
| Linux PC with a supported AMD card | ROCm |
| Large dataset or repeated training | A rented GPU, see [cloud GPUs compared](post:cloud-gpus-for-training-compared) |

Before any of these, check the data itself. A badly split or badly labelled dataset wastes free hours and paid ones alike. See [the YOLO dataset format](post:yolo-dataset-format-explained) and [splitting video frames without leakage](post:train-val-test-split-video-frames). If you are choosing a model for a small machine, [choosing a YOLO model size](post:choosing-yolo-model-size) helps, and [train YOLO on a custom dataset](post:train-yolo-on-a-custom-dataset) walks through a full run.

*Last checked: 23 December 2026.*
