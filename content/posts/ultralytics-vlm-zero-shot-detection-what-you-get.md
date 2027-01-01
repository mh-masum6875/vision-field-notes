---
title: "Ultralytics VLM: What You Get, What It Costs and Its Limits"
description: "Ultralytics VLM detects objects from class names alone. It is free for a limited time, has no public weights and runs on Ultralytics Platform."
category: "YOLO and Detection Basics"
date: 2026-12-07
updated: 2026-12-08
tags: [news, ultralytics, vlm, annotation, zero-shot, detection]
retired: true
---

Ultralytics VLM is a hosted model that draws bounding boxes from class names, with no training data. You give it names such as "forklift" or "safety helmet" and it returns boxes. It was announced on 2 December 2026 (US time), it is free for a limited time on Ultralytics Platform plans, and you cannot download it. It is mainly useful for making first-pass labels, not for running on your camera or edge box.

*Last checked 7 December 2026.*

## What was released

There are two sizes, according to the [Ultralytics VLM page](https://www.ultralytics.com/vlm): VLM1 2B and VLM1 4B. The API IDs are `vlm-2b` and `vlm-4b`. The [Platform annotation docs](https://docs.ultralytics.com/platform/data/annotation/) say you can use them in three places:

- In the annotation editor, on detection datasets with 1 to 200 classes. The 2B model is the default.
- In Batch Annotation, to label a whole dataset.
- Through `POST /v1/predict`, with `model` set to one of the two IDs and a list of classes.

The company's press release also says Enterprise customers can run it on their own premises. A different kind of model, [LightDecision-1](post:lightdecision-1-open-weight-decision-model), picks an option from a list instead of drawing boxes.

There is a live session about it on 9 December 2026, listed on the [event page](https://www.ultralytics.com/events/live-session/introducing-ultralytics-vlm). More detail may come out there.

## What it cannot do

These come from the FAQ in the Ultralytics docs:

- **No public weights.** It runs on Platform GPUs, so it will not work offline or on a device.
- **Boxes only.** It does not make polygons or segmentation labels.
- **No fine-tuning** on Platform.
- **No prompt field.** It detects the class names you give it. To change what it finds, rename the class.

The last point matters more than it looks. A class called `cls_3` will not work. Rename coded classes into a short description of the object before you run it.

## How accurate is it?

Ultralytics publishes a [VLM leaderboard](https://www.ultralytics.com/benchmarks/vlm). These are the vendor's own results, updated on 6 December 2026. A few rows:

| Model | mAP50 | mAP50-95 | Median time per image |
|---|---|---|---|
| Gemini 4 Carbon | 0.584 | 0.379 | 7.6 s |
| Claude Opus 5.5 | 0.526 | 0.325 | 2.7 s |
| Ultralytics VLM1 4B | 0.460 | 0.298 | 0.4 s |
| Ultralytics VLM1 2B | 0.435 | 0.278 | 0.3 s |

So the headline is speed, not accuracy. Several larger general models score higher on this test, and take longer per image. Ultralytics says its two models are the most accurate ones that Platform hosts itself, as opposed to the paid provider models. The announcement says "up to 12x faster" than frontier models. I did not find the exact comparison behind that figure.

Read the method before you trust a row. The test uses 10 random images from each of 36 detection datasets. The page itself says that is enough to rank models and domains, but not to certify the score on one dataset. Repeat runs move numbers by a few points. Request time also depends on the service and network, so your own timing may differ.

The docs add a warning that I would take seriously. Models that find nearly every object in everyday photos miss many objects in PCB, X-ray, retail and traffic images, and in some medical datasets. If your project is one of these, test first. For how to make that test fair, see [comparing two detectors fairly](post:comparing-two-detectors-fairly).

## What it costs

Ultralytics says it is free for a limited time on every Platform plan, including the free one. The docs say Batch Annotation and the API calls cost nothing with either model during that period. No end date is given, and no price for afterwards. Check the [pricing page](https://www.ultralytics.com/pricing) before you plan a large labelling job around it. Offers can differ by account and change without much notice. For a hosted model that reads video and bills per clip, see [GPT-6.3 Astra video understanding](post:gpt-6-3-astra-video-understanding-cost-and-access).

## Who this affects

**If you label your own data**, this is the interesting part. The suggested workflow is to label with the VLM, correct the boxes, then train a small YOLO model that you can export and run anywhere. This is ordinary [pseudo-labelling with a larger model](post:pseudo-labelling-with-a-larger-model), and the same risk applies. A box the model missed becomes "background" in your training set unless somebody adds it.

**If you deploy on cameras or edge devices**, nothing changes in your pipeline. This model does not run there.

**If you handle customer footage**, your images are uploaded and processed on Ultralytics infrastructure. The press release says they are not sent to a third-party AI provider. That is still an upload to a third party from your client's point of view. Get permission first, and read [privacy and ethics in camera analytics](post:privacy-and-ethics-camera-analytics).

**If you care about licences**, no licence terms for the VLM itself appeared on the pages I read. Do not assume the open source YOLO terms apply to a hosted service. Check the Platform terms, and see [YOLO licences explained](post:yolo-licenses-explained) for the model you train afterwards.

## What I would do now

1. Pick 50 to 100 images from your hardest conditions and label them carefully by hand.
2. Run both sizes on them with plain, descriptive class names.
3. Count missed objects and wrong boxes per class. Look at the images, not only the score.
4. If it saves you time, use it for first-pass labels and review every image. Checking for [label errors using model disagreements](post:find-label-errors-with-model-disagreements) helps afterwards.
5. If it misses too much, label by hand or try another model. The free period is not a reason to accept bad labels.

I have not run Ultralytics VLM myself. Everything here comes from the vendor's pages and release.

## Still unclear

- How long the free period lasts and what it will cost after.
- Rate limits, image size limits and the maximum number of boxes per image.
- Whether weights will ever be released.
- How well it does on your domain. The public benchmark cannot answer that.
