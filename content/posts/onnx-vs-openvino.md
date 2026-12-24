---
title: "ONNX vs OpenVINO: Differences and Which to Use"
description: "ONNX is a model format and OpenVINO an inference toolkit. How they work together, which hardware favours which, and how to choose for YOLO."
category: "Edge Hardware and Deployment"
date: 2026-12-03
updated: 2026-12-25
tags: [onnx, openvino, onnx-runtime, inference, edge-ai, yolo]
---

"ONNX vs OpenVINO" is one of the most searched comparisons in edge deployment, and it is a little misleading. ONNX is mainly a model *format*. OpenVINO is an inference *toolkit* from Intel. They are not direct rivals, and in many setups you use both: export a model to ONNX, then run it through OpenVINO. If you already use OpenVINO, check [what changed in OpenVINO 2026.5](post:openvino-2026-5-what-changed-before-you-upgrade) before you upgrade.

This article separates the pieces, shows where they overlap, and gives a simple way to choose for a YOLO detector. For CPU tuning details, see [ONNX Runtime vs OpenVINO on CPU: Which to Use and How to Tune It](post:cpu-only-inference-openvino-onnx-runtime).

## What ONNX is

ONNX (Open Neural Network Exchange) is an open file format for trained models. A model trained in PyTorch can be exported to a `.onnx` file, and many different tools can then load that file. The format describes the network's operations and weights so the model is not tied to the framework that trained it. The export step for YOLO is covered in [Export YOLO to ONNX and Run It with ONNX Runtime](post:export-yolo-to-onnx).

An `.onnx` file does not run by itself. You need a runtime to execute it.

## What ONNX Runtime is

ONNX Runtime is Microsoft's engine for running ONNX models. It works on several operating systems and hardware targets through *execution providers*: plug-ins that hand the work to the best backend for your hardware, such as the CPU, an NVIDIA GPU, or Intel's OpenVINO. People often say "ONNX" when they mean "ONNX Runtime", which adds to the confusion.

## What OpenVINO is

OpenVINO is Intel's toolkit for optimising and running models on Intel hardware: CPUs, integrated GPUs and, on newer machines, NPUs. It can read ONNX models directly, and it also has its own converted format (an `.xml` and `.bin` pair) that you can save and reload. Its strength is getting good speed out of ordinary Intel machines that have no discrete GPU, which describes a lot of industrial PCs and mini PCs.

## How they relate

- **ONNX** is the exchange format.
- **ONNX Runtime** runs ONNX models on many kinds of hardware.
- **OpenVINO** runs models, including ONNX ones, with optimisations aimed at Intel hardware.
- ONNX Runtime can use OpenVINO as one of its [execution providers](https://onnxruntime.ai/docs/execution-providers/OpenVINO-ExecutionProvider.html), so the two can be stacked.

So the real choice is usually between *runtime paths*: ONNX Runtime on its default CPU provider, ONNX Runtime with the OpenVINO provider, or OpenVINO used directly.

![One ONNX model file feeding three runtime paths: ONNX Runtime on its default provider, ONNX Runtime with the OpenVINO provider, and OpenVINO used directly.](img:onnx-vs-openvino-runtime-paths.png "One exported file, three ways to run it.")

## Which one to choose

| Situation | A sensible starting point |
|---|---|
| Intel CPU or integrated GPU, no discrete GPU | Try OpenVINO first |
| NVIDIA GPU | Use TensorRT or ONNX Runtime's CUDA provider, not OpenVINO |
| One code path across Windows, Linux and different hardware | ONNX Runtime |
| Running in a browser | ONNX Runtime Web (see [Running Object Detection in the Browser with ONNX Runtime Web](post:onnx-runtime-web-in-the-browser)) |
| Unsure | Export to ONNX once, then test the runtimes you can run |

This is a starting point, not a verdict. Speed depends on the exact model, input size, precision and CPU, so the only number you can trust is one you measured on your own machine. See [Measuring FPS and Latency Correctly](post:measuring-fps-and-latency-correctly) for how to time it fairly.

## What I measured on a laptop CPU

To put a number on this, I timed one model through three runtimes on my own laptop: an AMD Ryzen 5 4600H (6 cores, 12 threads), Windows 11, on mains power. The model is YOLO11s exported once to ONNX at 640x640 with opset 17, and the same `.onnx` file is fed to ONNX Runtime and to OpenVINO. Each number is the median of 200 forward passes after 20 warm-up passes, batch size 1, with a fixed random input. It is the forward pass only, with no pre-processing, NMS or drawing.

| Runtime | Run 1 median | Run 2 median |
|---|---|---|
| PyTorch 2.15 (CPU) | 161 ms | 162 ms |
| ONNX Runtime 1.32, CPU provider | 118 ms | 116 ms |
| OpenVINO 2026.5, `LATENCY` hint | 71 ms | 87 ms |
| OpenVINO 2026.5, `THROUGHPUT` hint | 144 ms | 135 ms |

![Bar chart of median forward-pass latency for YOLO11s on a Ryzen 5 4600H: PyTorch about 161 ms, ONNX Runtime about 117 ms, OpenVINO with the latency hint 71 to 87 ms, OpenVINO with the throughput hint 135 to 144 ms.](img:onnx-vs-openvino-measured.png "Two runs of the same script, a few minutes apart.")

Three things stood out:

- **OpenVINO was the fastest here even though this is an AMD chip.** It is built for Intel hardware, and its [CPU plugin documentation](https://docs.openvino.ai/2026/openvino-workflow/running-inference/inference-devices-and-modes/cpu-device.html) names Intel x86-64 and Arm processors, not AMD. It still ran well here, so it is worth a test on AMD too.
- **The performance hint mattered more than the choice of runtime.** With one frame at a time, the [`THROUGHPUT` hint](https://docs.openvino.ai/2026/openvino-workflow/running-inference/optimize-inference/high-level-performance-hints.html) was about 1.5 to 2 times slower than `LATENCY`. That hint is meant for many requests in parallel, which is not what this test does.
- **OpenVINO was also the least steady.** Its median moved from 71 ms to 87 ms between runs and its slowest 5% of frames reached 90 to 176 ms. ONNX Runtime stayed within 2 ms run to run.

The outputs agreed: the largest difference from the PyTorch output was 0.0008 for ONNX Runtime and 0.0013 for OpenVINO, on raw values that go up to several hundred, so no runtime changed the detections.

**Update, 25 December 2026:** I repeated the OpenVINO measurement on the same laptop while other programs were running. With the latency hint it gave 137 to 166 ms for YOLO11s at 640 (three repeats each, with default threads, 6 threads and no settings), while ONNX Runtime gave about 145 ms. So I could not reproduce the 71 to 87 ms above, and in that busier run OpenVINO was not faster than ONNX Runtime. I do not know the cause; the machine being busier is a guess I have not tested. Treat the OpenVINO figures in the table as a best case and see [OpenVINO vs ONNX Runtime for YOLO11 on an AMD Ryzen CPU](post:openvino-vs-onnx-runtime-yolo11-amd-ryzen) for the full re-test.

This is one model on one laptop, so read it as a worked example and not a ranking. The script is [in the blog's repository](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/cpu_runtimes.py); run it on your own machine and expect different numbers.

## Exporting a YOLO model for both

With the Ultralytics package the export is a single call per format. A typical flow is to export ONNX first and, if you are on Intel hardware, export OpenVINO as well:

```python
from ultralytics import YOLO

model = YOLO("yolo11n.pt")
model.export(format="onnx")       # creates yolo11n.onnx
model.export(format="openvino")   # creates a yolo11n_openvino_model folder
```

Check the current [Ultralytics export documentation](https://docs.ultralytics.com/modes/export/) for the exact arguments your version supports, such as input size, half precision and INT8. For the idea behind INT8, see [INT8 Quantization for Detectors: Benefits and Risks](post:int8-quantization-explained).

## A fair way to compare them

1. Use the same exported model weights and the same input size for every runtime.
2. Use the same video clip, and include the first-frame warm-up separately from the steady-state timing.
3. Record frames per second and per-frame latency, and watch CPU use and temperature as well (see [Thermal Throttling on Edge Devices: Detecting It and Planning for It](post:thermal-throttling-on-edge-devices)).
4. Check that the detections match. A faster runtime that changes the results, for example through lower precision, is not a like-for-like win.

## ONNX vs OpenVINO for Frigate and similar NVR software

Frigate and other camera recording software let you pick a detector backend, and the options on offer change between versions. The choice follows the same logic as above: Intel hardware favours the OpenVINO route, while other setups may use ONNX or an accelerator. Read the documentation for your installed version before choosing, since supported detector types and model formats are updated often.

## Summary

ONNX is the file format, ONNX Runtime and OpenVINO are engines that can run it, and they can work together. On Intel hardware without a discrete GPU, OpenVINO is usually worth testing; for broad portability, ONNX Runtime is the common base. Export once, measure on your own hardware, and let your measured frame rate and matching detections decide.
