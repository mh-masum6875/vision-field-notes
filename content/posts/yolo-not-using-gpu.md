---
title: "YOLO Not Using the GPU? How to Check and Fix It"
description: "YOLO running on the CPU although you have an NVIDIA card? Four quick checks, the usual fix for a CPU-only PyTorch install, and timings from my laptop."
category: "Tools and Workflow"
date: 2026-12-31
tags: [yolo, pytorch, cuda, gpu, troubleshooting]
---

If YOLO is slow and your NVIDIA card sits idle, the usual cause is not YOLO. It is the PyTorch build underneath it. These checks take about two minutes.

## Check what PyTorch can see

```python
import torch

print(torch.__version__)
print(torch.cuda.is_available())
if torch.cuda.is_available():
    print(torch.cuda.get_device_name(0))
```

On my laptop this prints `2.14.1+cu126`, `True` and `NVIDIA GeForce RTX 3050 Laptop GPU`.

Read the first two lines together:

| What you see | What it means |
|---|---|
| Version ends in `+cpu`, and `False` | You installed a CPU-only build |
| Version ends in `+cu...`, and `False` | The build is right, the driver or the environment is the problem |
| `True` | PyTorch is fine, so look at how you call the model |

## Fix a CPU-only build

This is common on Windows, where a plain `pip install torch` can give you the CPU build. Remove it and install a CUDA build:

```bash
pip uninstall torch torchvision
```

Then open the selector on [pytorch.org](https://pytorch.org/get-started/locally/), pick your system and a CUDA version, and run the command it gives you. It includes an `--index-url` that ends in something like `cu126`. Run the check above again before going further.

Do this inside the same virtual environment your script uses. A second Python on the same machine is an easy way to fix one install and run the other. [Setting up a Python environment for computer vision](post:python-environment-for-computer-vision) covers how to keep them apart.

## If the build is right but it still says False

1. Run `nvidia-smi` in a terminal. If it fails, install or update the NVIDIA driver.
2. Check that `CUDA_VISIBLE_DEVICES` is not set to an empty value or to `-1`.
3. In Docker, start the container with `--gpus all`. Without it the container cannot see the card.
4. AMD and Intel graphics do not use CUDA. The steps above will not help there; exporting the model is usually the better route, see [ONNX vs OpenVINO](post:onnx-vs-openvino).

## Tell Ultralytics which device to use

Ask for the GPU explicitly, so a problem shows up as an error instead of a silent slow run:

```python
from ultralytics import YOLO

model = YOLO("yolo11n.pt")
results = model.predict("bus.jpg", device=0)
```

For training, pass the same argument to `model.train(...)`. The line Ultralytics prints at start-up names the device it picked, so read it once.

## How much difference it should make

These are my timings on an RTX 3050 laptop with a Ryzen 5 4600H, one image (`bus.jpg`) at 640, total time including pre-processing and NMS:

| Model | GPU | CPU |
|---|---|---|
| YOLO11n | 16.6 ms | 52.1 ms |
| YOLO11s | 16.9 ms | 107.4 ms |
| YOLO11m | 26.6 ms | 260.5 ms |
| YOLO11l | 33.6 ms | 337.9 ms |

The gap grows with the model. With the nano model it is about three times, with the large one about ten. So if you test with nano only, a GPU that works can look barely faster than the CPU.

The very first call is much slower on both. Do not judge from it; see [why the first YOLO inference takes seconds](post:yolo-first-inference-is-slow-warmup).

## Still slow with the GPU in use

- Watch `nvidia-smi` while it runs. Low use usually means the program is waiting for frames, not for the model.
- Decoding video on the CPU can cost more than inference. See [hardware video decoding](post:hardware-video-decoding-on-edge).
- Measure each stage separately before changing anything. [Measuring FPS and latency correctly](post:measuring-fps-and-latency-correctly) shows how.

No NVIDIA card at all? You can still [train YOLO without one](post:train-yolo-without-an-nvidia-gpu).

## Related reading

- [RTX 3050 laptop vs CPU: YOLO11 speed](post:laptop-rtx-3050-vs-cpu-yolo11-speed)
- [YOLO object detection in Python for beginners](post:yolo-object-detection-in-python-beginner-tutorial)
