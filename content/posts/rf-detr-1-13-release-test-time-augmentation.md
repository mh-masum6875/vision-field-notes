---
title: "RF-DETR 1.13.0: Test-Time Augmentation and Other Changes"
description: "RF-DETR 1.13.0 adds opt-in TTA, drops transformers from the core install and reads rotated photos upright. What to check before upgrading."
category: "YOLO and Detection Basics"
date: 2026-12-07
updated: 2026-12-12
tags: [news, rf-detr, detection, inference, training]
retired: true
---

RF-DETR 1.13.0, released on 4 December 2026, changes three things most users will notice. You can now switch on test-time augmentation (TTA) at prediction time. A plain `pip install rfdetr` no longer pulls in `transformers`. And photos with a camera orientation tag are now read upright. The last two can affect code or labels you already have, so read them before you upgrade.

*Last checked 12 December 2026.*

**Update, 10 December 2026:** [RF-DETR 1.13.1](https://github.com/roboflow/rf-detr/releases/tag/1.13.1) came out on 8 December, so upgrade to that rather than 1.13.0. It fixes training: rotations and other geometric transforms in `aug_config` now run before the square resize, `predict()` and `export()` straight after `train()` use your best checkpoint, and `batch_size="auto"` measures the GPU you are training on. A run that does not train on a CUDA GPU now needs a whole number for `batch_size`. The release notes list no breaking changes, but some training results will differ from 1.13.0. Two of the smaller fixes in it, for the per-class AP plots and for reading annotation files as UTF-8 in the benchmark helpers, are my own contributions.

The details below come from the [official release notes](https://github.com/roboflow/rf-detr/releases/tag/1.13.0) and the project's [TTA documentation](https://rfdetr.roboflow.com/latest/learn/tta/).
**Update, 12 December 2026:** [RF-DETR 1.13.2](https://github.com/roboflow/rf-detr/releases/tag/1.13.2) came out on 12 December and is now the patch to install. The release notes call it a drop-in upgrade for most users, with no breaking changes. The fix to act on is for Core ML: a model exported with `coreml_neural_engine=True` returned wrong detections on the Neural Engine of the iPhone 14 Pro Max and the 15 Pro, 16 Pro, 17 and 17 Pro (A16 to A19 Pro chips). Upgrading is not enough, so [export those models again](https://github.com/roboflow/rf-detr/pull/1821) and check them on a real phone. It also fixes `run_test=True` on Roboflow YOLO exports, keeps class names when keypoint checkpoints are loaded, and downloads COCO over HTTPS with a checksum. If a proxy or firewall limits your downloads, the notes say to allow `s3.amazonaws.com`.


## Test-time augmentation

TTA runs the model on several versions of one image and merges the results. It needs no retraining and is off unless you ask for it:

```python
from rfdetr import RFDETRInference, RFDETRSmall, TTAConfig

predictor = RFDETRInference(RFDETRSmall())
detections = predictor.predict("image.jpg", threshold=0.5, tta=TTAConfig())
```

The default `TTAConfig()` uses four views: the original and three zoomed ones. The release notes report these gains in box AP on COCO val2017, at 3 to 4 times the latency of one plain call:

| Model | Reported box AP gain |
| --- | --- |
| Nano | +4.02 |
| Small | +3.11 |
| Large | +1.96 |

Read those figures with their conditions. The documentation says they were measured on pretrained COCO checkpoints, on one high-end NVIDIA server GPU, with a development build of 1.13.0. It says results on CPUs, on other GPUs and on fine-tuned datasets are not established.

The same page also makes a point I would put first. If your limit is latency, a larger model can be the better buy. In its measurements, plain Small was both slightly more accurate and much faster than Nano with TTA. So try the next model size before you try TTA. I wrote about that trade in [when test-time augmentation is worth the cost](post:test-time-augmentation-for-detection).

Two more practical points from the documentation:

- **Re-tune your threshold.** A view that misses an object counts as zero in the merged score, so scores run lower with TTA on.
- **It has limits.** It works with detection and segmentation models. Keypoint models, `inference()` snapshots and exported runtimes refuse multiple views.

That second point matters for deployment. If you ship an ONNX, TensorRT or OpenVINO export, this feature is not available in that path.

## transformers is no longer installed

The core package no longer depends on `transformers`. According to the release notes, you do not need it to predict, to train from RF-DETR weights or to load checkpoints without LoRA.

What can break is your own code. If a script imports `transformers`, `tokenizers`, `huggingface_hub` or `safetensors` and relied on `rfdetr` to bring them in, a fresh environment will now fail at import. Add them to your requirements file yourself. The `train` and `lora` extras still pull them in.

This is easy to miss on an old machine, where the packages are already installed. Test the upgrade in a clean environment. See [setting up a clean Python environment](post:python-environment-for-computer-vision) if you do not have a routine for that.

## Rotated photos are read upright

Phones often store a photo sideways and add a tag that tells viewers to turn it. RF-DETR now applies that tag in training, prediction and export helpers, so the model sees what your annotation tool showed you.

If your boxes were drawn on the upright photo, this fixes a mismatch. If your boxes were drawn on the stored, unrotated pixels, they will no longer line up. The release notes say to regenerate those labels or strip the orientation data, and to repack affected WebDataset splits.

Check this before your next training run. Draw the labels on a handful of phone photos after upgrading and look at them. A silent shift like this belongs to the same family as other [preprocessing mismatches that cost accuracy](post:preprocessing-mismatches-that-cost-accuracy).

## Other changes worth checking

- `measure_latency()` results gain extra fields, so code that unpacks them into three names will raise an error.
- The `eval_ema_only` setting is removed. Delete it from saved training configs before reusing them.
- ONNX Runtime prediction on CPU now uses every logical core the process is allowed to use. If other services share the machine, cap it with `runtime_options={"num_threads": N}`.
- TensorRT versions 11.5 and newer are excluded for now.
- TensorRT INT8 export places FP16 layers differently, so rebuild INT8 engines. If INT8 is new to you, start with [INT8 quantization for detectors](post:int8-quantization-explained).
- There is a new ExecuTorch backend that uses TensorRT. It is Linux only and needs a recent NVIDIA GPU.

## What to do now

1. If a system is working in production, pin `rfdetr==1.12.1` until you have tested the new version.
2. Install 1.13.0 in a clean environment and run your own scripts, to catch missing imports.
3. Check labels on rotated photos before training.
4. Rebuild any INT8 engines and compare their results with the old ones on a fixed set of images.
5. Only then try TTA, and compare it with a larger model at the same latency.

## What is still unclear

I have not run 1.13.0 myself, so I am not giving numbers of my own. The main open question is how much TTA helps on a custom dataset with your camera angles and object sizes. The documented gains do not answer that. Measure it on your own validation set, and measure the time per image on the hardware you will deploy on.
