---
title: "Export YOLO to the RDK X5 with format=rdk: What You Need"
description: "Ultralytics 8.4.236 exports YOLO to the D-Robotics RDK X5 BPU. Requirements, the command, what you get and the limits."
category: "Edge Hardware and Deployment"
date: 2026-12-13
tags: [news, yolo26, edge, deployment, quantization]
---

You can now export a YOLO model to the D-Robotics RDK X5 with one Ultralytics command, `format=rdk`. It arrived in Ultralytics 8.4.236 on 12 December 2026. You need an x86-64 Linux PC for the export, a separate Python 3.10 environment for the D-Robotics compiler, and calibration images, because the output is INT8 only. You then copy the result to the board and run it with your own code.

*Last checked 13 December 2026.*

## What changed

The RDK X5 is a robotics development board with a neural accelerator that D-Robotics calls the BPU. D-Robotics already had [conversion examples for Ultralytics models](https://github.com/D-Robotics/rdk_model_zoo/tree/main/samples/vision/ultralytics_yolo/conversion) in its Model Zoo. The new part is that the Ultralytics exporter now runs the compile and calibration steps for you. The details are in the [8.4.236 release notes](https://github.com/ultralytics/ultralytics/releases/tag/v8.4.236) and the [pull request](https://github.com/ultralytics/ultralytics/pull/24019).

Who this affects: people who own an RDK X5 and have their own trained checkpoint. If you use a Raspberry Pi, a Jetson or another accelerator, nothing changes for you.

## How to export

The compiler comes from the [rdkx5-yolo-mapper package on PyPI](https://pypi.org/project/rdkx5-yolo-mapper/). It only runs on Python 3.10 and pins old versions of common libraries, so keep it in its own virtual environment. The documentation gives these steps:

```bash
python3.10 -m venv rdk-mapper
rdk-mapper/bin/pip install rdkx5-yolo-mapper==1.0.1
export PATH="$PATH:$PWD/rdk-mapper/bin"
```

Then, in your usual environment:

```bash
pip install -U ultralytics onnx onnxslim onnxruntime
yolo export model=yolo26n.pt format=rdk data=coco8.yaml
```

Note that the mapper directory goes at the end of `PATH`, so it does not take over your normal Python. The package needs glibc 2.35 or newer. The [RDK export guide](https://docs.ultralytics.com/integrations/rdk/) says the export was tested on Debian 12 and that Ubuntu 24.04 also works. On Debian 13 the compiler fails with an executable stack error.

## What you get

The export writes a folder such as `yolo26n_rdk_model/` with:

- a compiled `.bin` model for the BPU
- `metadata.yaml` with class names, task and image size
- `tail.onnx`, only for detection, segmentation, pose and OBB models

`tail.onnx` matters. The board runs the main part of the network, and you run this small file on the CPU to decode the outputs. The guide explains why: compiling the whole detection graph as one INT8 model lost a lot of accuracy, because one scale cannot hold the box values.

Ultralytics does not load the exported model. `YOLO("yolo26n_rdk_model")` fails on purpose. You run the `.bin` with the D-Robotics runtime, feed it an NV12 image, pass the outputs to `tail.onnx`, then apply NMS. Exporting with `nms=False` uses the NMS-free head of YOLO26 and skips that last step. If NMS is new to you, read [IoU and NMS explained](post:iou-and-nms-explained).

## Calibration is the part to get right

`coco8.yaml` has only four validation images. It is fine for checking that the export runs, and not enough for a model you will deploy. The exporter recommends more than 300 images, and they should look like the footage the model will see: same cameras, same lighting, same object sizes. Point `data` at your own dataset YAML.

For background on what INT8 costs, see [INT8 quantization explained](post:int8-quantization-explained).

## Accuracy and speed, as reported

These numbers are not mine. I have not run this board.

The pull request reports YOLO26n detection on a 500 image subset of COCO at 0.442 mAP50-95 in PyTorch FP32 and 0.415 in the x86 simulator, using 40 separate calibration images. That is one model, one task and a subset, so do not read it as the loss you will get.

For speed, D-Robotics reported about 15 ms per request for the compiled model on an 8 GB board, and about 106 FPS with two requests at once. Those timings leave out image preparation, output transfer, `tail.onnx` and NMS. Your end to end rate will be lower. See [measuring FPS and latency correctly](post:measuring-fps-and-latency-correctly) before you compare it with other boards.

## Limits to know before you start

- INT8 only. Asking for FP16 or FP32 raises an error.
- Batch size 1 and a fixed input shape. To change the image size, export again.
- No embedded NMS. `nms=True` is ignored with a log message.
- The export host must be x86-64 Linux. You cannot export on the board itself or on Windows without a Linux environment that meets the requirements.
- The compiled model is for the RDK X5 only, not other D-Robotics boards.
- There is no export to this target from the Ultralytics Platform.

## What to do now

If you have the board, upgrade, export once with `coco8.yaml` to prove the toolchain works, then export again with your own calibration images. Compare accuracy in the `rdkx5-sim` simulator on your own validation set, then time the whole pipeline on the board. Keep the default ONNX export of the same checkpoint so you have a reference. [Export YOLO to ONNX](post:export-yolo-to-onnx) covers that.

Also check the [Ultralytics licence terms](post:yolo-licenses-explained) if the board is going into a commercial product.

## What is still unclear

The accuracy figures cover YOLO26n detection. The pull request says the other tasks compile and their output shapes were checked, but their accuracy on this configuration was not measured. The documentation mentions that a YOLO11 detection model also exported, and says little about older model families. I found no independent test of the new exporter yet, which is normal for something released a day ago.
