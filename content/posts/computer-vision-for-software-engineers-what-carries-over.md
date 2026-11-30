---
title: "Computer Vision for Software Engineers: What Carries Over and What Doesn't"
description: "Moving from software engineering to computer vision? Which habits carry over, which ideas are new, and the mistakes engineers make in their first vision project."
category: "Career and Freelancing"
date: 2026-11-30
tags: [career, software-engineering, learning, testing, data]
---

If you already write software for a living, computer vision is less of a jump than it looks. You do not need to start from linear algebra textbooks. Most of what makes a vision system work in practice is engineering: reading data carefully, testing, versioning, monitoring and deployment.

The harder part is that a few of your habits will mislead you. Code is deterministic and a model is not. This article sorts the two groups, so you know where to rely on what you have and where to slow down. For a learning order, see the [Computer Vision Engineer Roadmap](post:computer-vision-engineer-roadmap).

## What carries over

**Version control and reproducibility.** Training runs, datasets and configuration need the same discipline as code. If you cannot say which data and settings produced a model, you cannot debug it.

**Testing.** You already know to keep tests out of the code you are changing. The vision version is a held-out test set and a fixed set of clips you re-run after every change. [Building a replay set](post:building-a-replay-set) shows one way.

**Profiling.** Slow pipelines are usually slow in decoding, resizing or copying frames, not in the model. Measure before you optimise. [Profiling a Python Vision Pipeline](post:profiling-a-python-vision-pipeline) covers the usual culprits.

**Deployment and monitoring.** Containers, logs, health checks, rollbacks and alerting all apply directly. Unattended devices need the same care as any service. See [Watchdogs for Unattended Edge Boxes](post:watchdogs-for-unattended-edge-boxes).

**Reading documentation and source.** Vision libraries change defaults between releases. The engineers who check the docs rather than remember old behaviour avoid a lot of quiet bugs.

## What is genuinely new

**The output is a probability-like score, not a fact.** A detector says "person, 0.82", and that number is not a calibrated chance of being right. You choose a threshold, and the threshold trades missed objects against false alarms. Read [Detector Confidence Is Not a Probability](post:detector-confidence-is-not-a-probability) before you wire a score into any rule.

**Your data is part of the program.** In normal software, behaviour comes from code you wrote. Here it comes from the examples the model saw. A bug can live in a mislabelled image, an unbalanced class or a camera the training set never included. Label quality deserves the same attention as code review: [Measuring Label Quality](post:measuring-label-quality-annotator-agreement).

**Failure is gradual and conditional.** A function either works or throws. A model works well in daylight and badly at night, or on one camera and not another. You find this by slicing results by condition, not by one overall number.

**Pre-processing must match training.** Resizing, colour order and normalisation are part of the model. A mismatch usually does not crash. It just makes results worse. See [Preprocessing Mismatches That Cost Accuracy](post:preprocessing-mismatches-that-cost-accuracy).

**The real world changes under you.** Cameras get moved, cleaned or replaced, seasons change, and traffic patterns shift. A model that was good last quarter can drift without any code change. Watch the input conditions and the alert rates over time, not just whether the service is up.

![Two columns. Carries over: version control, testing, profiling, deployment and monitoring. New: scores are not facts, data is part of the program, failure depends on conditions, pre-processing must match, and the world drifts.](img:computer-vision-for-software-engineers-what-carries-over-two-columns.png "Caption: Most of the engineering you know still applies. The new parts are about data and uncertainty.")

## Common mistakes engineers make first

1. **Judging the model by one accuracy number.** Break results down by camera, time of day and object size instead.
2. **Tuning thresholds on the test set.** Once you adjust against it, it no longer tells you the truth.
3. **Assuming a bug is in the model.** Check the frames your code actually feeds in. Colour order, resizing and decoding errors are far more common than a bad network.
4. **Optimising speed before accuracy is known.** A fast model that misses the objects you care about is not progress.
5. **Skipping a look at the data.** Opening a few hundred images by hand finds problems no metric will.

## A sensible first project

Pick something small and visible, and finish it end to end:

1. Choose one task, such as counting people through a door.
2. Collect or download a small, honest dataset.
3. Run a pretrained detector first and save the failures.
4. Fine-tune only if the failures justify it ([Train YOLO on a Custom Dataset](post:train-yolo-on-a-custom-dataset)).
5. Export and run it on the hardware you would really use ([Export YOLO to ONNX](post:export-yolo-to-onnx)).
6. Write down what it gets wrong, and what you would do next.

A finished project with an honest list of limits teaches more than three half-trained experiments.

## Checklist

- [ ] Datasets and configs are versioned like code
- [ ] A held-out test set exists and is never tuned against
- [ ] Results are sliced by condition, not just averaged
- [ ] You have looked at real input frames, not only metrics
- [ ] Threshold choices are written down with the reason
- [ ] Monitoring covers input conditions, not just uptime

## Next steps

Brush up the library you will use most in [OpenCV Essentials for CV Engineers](post:opencv-essentials-for-cv-engineers), then work through the roadmap one step at a time.
