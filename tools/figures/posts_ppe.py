"""Writes the three construction-safety posts and their charts from tools/bench/results_month/acc/ppe_*.json.
Run from tools/figures: PYTHONPATH=. python posts_ppe.py"""
from pathlib import Path
from monthlib import bars, lines, load

POSTS = Path(__file__).resolve().parents[2] / "content" / "posts"
g = lambda n: load(f"acc/ppe_{n}")
base = g("base")
CLASSES = ["person", "helmet", "vest", "no-vest", "no-helmet"]
SCRIPT = "[month_accuracy.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/month_accuracy.py)"
RES = "[results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_month/acc)"
SETUP = f"""## What I measured

The model is a YOLO11s I fine-tuned at 640 pixels on the [Construction Safety dataset](https://universe.roboflow.com/roboflow-100/construction-safety-gsnvb) (part of Roboflow 100, CC BY 4.0), with five labels: person, helmet, vest, no-helmet and no-vest. The training code is in [workplace-safety-vision](https://github.com/mh-masum6875/workplace-safety-vision). I scored it with pycocotools on {base['images']} images: the validation and test splits together.

Two warnings before the numbers. The validation split was used to pick the best checkpoint during training, so these scores are a little kinder than a clean test would be. And the publisher of the dataset stretched every image to a 640x640 square, which real camera footage is not."""
RUN = f"""## Run it yourself

The script is {SCRIPT} with the dataset argument `ppe`, and each setting has its own JSON file in the {RES}. It needs `ultralytics` and `pycocotools`."""


def write(slug, title, desc, category, date, tags, body):
    (POSTS / f"{slug}.md").write_text(f"""---
title: "{title}"
description: "{desc}"
category: "{category}"
date: {date}
tags: [{tags}]
---

{body.strip()}
""", encoding="utf-8", newline="\n")
    print(slug, len(body.split()))


def row(n, label):
    d = g(n)
    return f"| {label} | {d['AP50']:.3f} | {d['AP']:.3f} | {d['AP_small']:.3f} |"


# 1. input size above the training size
slug = "input-size-above-training-size-hurts-custom-yolo"
sizes = [320, 416, 512, 640, 768, 960, 1280]
S = {s: g(f"size_{s}") for s in sizes}
t = g("tile2_full")
bars(f"{slug}.png", [str(s) for s in sizes], [("AP50", [S[s]["AP50"] for s in sizes]), ("AP (0.5 to 0.95)", [S[s]["AP"] for s in sizes])],
     "Score (higher is better)", "A YOLO11s trained at 640, evaluated at other input sizes", ylim=(0, 1))
table = "\n".join(row(f"size_{s}", f"{s}{' (training size)' if s == 640 else ''}") for s in sizes)
cls = "\n".join(f"| {c} | {S[320]['per_class'][c]['AP50']:.3f} | {S[640]['per_class'][c]['AP50']:.3f} | {S[1280]['per_class'][c]['AP50']:.3f} |" for c in CLASSES)
write(slug, "A Bigger Input Size Made My Custom YOLO Worse",
      f"A YOLO11s trained at 640 lost accuracy at 1280: AP50 fell from {S[640]['AP50']:.2f} to {S[1280]['AP50']:.2f}. Measured on a construction safety set, with tiling and per-class numbers.",
      "YOLO and Detection Basics", "2027-01-05", "yolo, input-size, imgsz, custom-training, accuracy", f"""
Advice for a detector that misses things often starts with "raise imgsz". On my construction safety model that advice was wrong. Above the size it was trained at, accuracy went down, and at 1280 it went down a lot.

{SETUP}

## Results by input size

| Input size | AP50 | AP (0.5 to 0.95) | AP on small objects |
|---|---|---|---|
{table}

![Bar chart of AP50 and AP for input sizes 320 to 1280; both peak at 640 and fall sharply at 960 and 1280](img:{slug}.png "Construction safety model, {base['images']} images.")

640 was the best size. Going down to 320 cost little on AP50 ({S[640]['AP50']:.3f} to {S[320]['AP50']:.3f}), although small objects suffered badly ({S[640]['AP_small']:.3f} to {S[320]['AP_small']:.3f}). Going up to 1280 cost far more, and it did not even help small objects ({S[1280]['AP_small']:.3f}).

## Which labels suffered

| Label | AP50 at 320 | AP50 at 640 | AP50 at 1280 |
|---|---|---|---|
{cls}

The person label is the clearest case: {S[320]['per_class']['person']['AP50']:.3f} at 320, {S[640]['per_class']['person']['AP50']:.3f} at 640 and {S[1280]['per_class']['person']['AP50']:.3f} at 1280. People are the largest objects in these photos. At 1280 they are about twice as large, in pixels, as anything the model saw in training.

## Tiling did the same thing

I also cut each image into a 2x2 grid with some overlap, ran the model on every tile and on the whole image, and merged the boxes. Tiling is a normal way to find small objects, see [class imbalance and small objects](post:class-imbalance-and-small-objects). Here AP50 fell from {base['AP50']:.3f} to {t['AP50']:.3f}, with person at {t['per_class']['person']['AP50']:.3f}.

My explanation is that both tricks enlarge objects beyond the range the model learned, and that large objects cut in half by a tile edge add wrong boxes. I have not tested that explanation on its own, so treat it as a likely guess.

## What to do with it

- Evaluate your model at the input sizes you are thinking of using, before changing `imgsz` in production.
- If you need a larger input, train at that size too.
- Try tiling on a labelled sample first. It helps when objects are tiny compared with the frame, which was not the case here.

For the speed side of the choice see [latency by input size](post:yolo-input-size-cpu-latency-measured) and [input resolution or model size](post:input-resolution-or-model-size).

## Limits

One model, one dataset of close-range daytime photos, already stretched to 640x640. A model trained with strong scale augmentation, or footage where people are very small in a wide frame, could behave differently.

{RUN}

## Summary

For this model the training size was the best test size. Bigger was slower and clearly worse.
""")

# 2. image damage
slug = "what-image-damage-does-to-a-ppe-detector"
damage = [("none", "base"), ("JPEG quality 50", "damage_jpeg50"), ("JPEG quality 20", "damage_jpeg20"), ("JPEG quality 10", "damage_jpeg10"),
          ("blur, sigma 1", "damage_blur1"), ("blur, sigma 2", "damage_blur2"), ("blur, sigma 3", "damage_blur3"),
          ("brightness 40%", "damage_dark40"), ("brightness 15%", "damage_dark15"), ("brightness 8%", "damage_dark8"),
          ("noise, sigma 10", "damage_noise10"), ("noise, sigma 20", "damage_noise20"), ("noise, sigma 40", "damage_noise40"),
          ("half resolution", "damage_lowres50"), ("quarter resolution", "damage_lowres25"), ("grayscale", "damage_gray")]
bars(f"{slug}.png", [a for a, _ in damage], [("AP50", [g(n)["AP50"] for _, n in damage])], "AP50 (higher is better)",
     "Construction safety detector on damaged images", ylim=(0, 0.95), rotate=40)
table = "\n".join(row(n, a) for a, n in damage)
worst = lambda n, c: g(n)["per_class"][c]["AP50"]
cls = "\n".join(f"| {c} | {worst('base', c):.3f} | {worst('damage_blur3', c):.3f} | {worst('damage_dark8', c):.3f} | {worst('damage_noise40', c):.3f} | {worst('damage_gray', c):.3f} |" for c in CLASSES)
gr = g("damage_gray")
write(slug, "What Blur, Noise and Darkness Do to a PPE Detector",
      "I damaged the test images of a helmet and vest detector 15 ways: JPEG, blur, darkness, noise, low resolution, grayscale. Scores per label.",
      "Video Analytics", "2027-01-09", "ppe, robustness, blur, low-light, yolo", f"""
A safety camera does not get the clean photos a model was trained on. It gets compression, motion, dusk and sensor noise. I took one helmet and vest detector and damaged its test images in controlled steps to see which of these matters.

{SETUP}

Each kind of damage was applied to the image before the model saw it. The labels stayed the same. Blur is a Gaussian blur, noise is Gaussian noise added to pixel values, brightness is a straight multiply, and low resolution means shrinking the image and scaling it back up.

## Results

| Damage | AP50 | AP (0.5 to 0.95) | AP on small objects |
|---|---|---|---|
{table}

![Bar chart of AP50 for sixteen kinds of image damage, with heavy noise, very low light and grayscale far below the clean score](img:{slug}.png "AP50 on {base['images']} images.")

Three things stand out.

JPEG compression was mild until quality got very low. At quality 50 the score was the same as clean within noise ({g('damage_jpeg50')['AP50']:.3f} against {base['AP50']:.3f}).

Darkness was also tolerated down to a point. At 40% brightness AP50 was {g('damage_dark40')['AP50']:.3f}. At 8% it was {g('damage_dark8')['AP50']:.3f}. This is darkness without the noise a real camera adds at night, so real night footage will be worse.

Sensor noise was the harshest: sigma 40 left AP50 at {g('damage_noise40')['AP50']:.3f}.

## Which labels broke first

| Label | Clean | Blur 3 | Brightness 8% | Noise 40 | Grayscale |
|---|---|---|---|---|---|
{cls}

Grayscale cost a lot (AP50 {gr['AP50']:.3f}), which makes sense for this job: high-visibility vests are recognised largely by colour. An infrared night camera produces grayscale pictures, so a vest model trained on daytime colour photos should be tested on infrared footage before anyone relies on it. See [day and night switching with an IR cut filter](post:day-night-switching-ir-cut-filter).

## What to do with it

- Check exposure and gain first. A short shutter with high gain swaps blur for noise; see [exposure, shutter speed and gain](post:exposure-shutter-speed-and-gain-for-detection).
- Do not worry about moderate JPEG compression for this kind of detector.
- If cameras switch to infrared, collect and label infrared frames.
- Add a check for a dirty or blurred camera, see [detecting a blocked or moved camera](post:detect-dirty-blocked-moved-camera).
- Put the damage you expect into training augmentation and measure again. I did not do that here.

## Limits

The damage is synthetic and applied one kind at a time. The source images are close-range photos. {base['images']} images is a small set, so differences of a point or two mean little.

{RUN}

## Summary

For this detector: compression mild, moderate darkness tolerable, blur, heavy noise and loss of colour serious. Test your own model the same way; it takes a few minutes.
""")

# 3. confidence threshold
slug = "choose-confidence-threshold-precision-recall-ppe"
T = base["thresholds"]
keys = ["0.1", "0.2", "0.25", "0.3", "0.4", "0.5", "0.6", "0.7", "0.8"]
lines(f"{slug}.png", [float(k) for k in keys], [(n, [T[k]["all"][n] for k in keys]) for n in ("precision", "recall", "f1")],
      "Confidence threshold", "Score at IoU 0.5", "Precision, recall and F1 against confidence threshold", ylim=(0, 1))
table = "\n".join(f"| {k} | {T[k]['all']['precision']:.3f} | {T[k]['all']['recall']:.3f} | {T[k]['all']['f1']:.3f} | {T[k]['all']['boxes']} | {T[k]['all']['false']} |" for k in keys)
best = max(T, key=lambda k: T[k]["all"]["f1"])
pbest = max(T, key=lambda k: T[k]["person"]["f1"])
write(slug, "How to Choose a YOLO Confidence Threshold From Data",
      "Precision, recall, F1 and false box counts at thirteen confidence thresholds for a helmet and vest detector, and how to pick one for your use.",
      "YOLO and Detection Basics", "2027-01-13", "yolo, confidence-threshold, precision, recall, evaluation", f"""
The default confidence threshold in Ultralytics prediction is 0.25. It is a default, not an answer. Here is the same detector scored at different thresholds, with the number of false boxes each one produces.

{SETUP}

A box counts as correct when it overlaps a labelled box of the same class with IoU of at least 0.5. See [IoU and non-maximum suppression](post:iou-and-nms-explained) if that term is new.

## Results

| Threshold | Precision | Recall | F1 | Boxes reported | False boxes |
|---|---|---|---|---|---|
{table}

![Line chart: precision rises and recall falls as the confidence threshold goes up, with F1 highest near 0.4](img:{slug}.png "All five labels together, {base['images']} images.")

F1, which balances precision and recall equally, was highest at {best} ({T[best]['all']['f1']:.3f}). For the person label alone the best F1 was at {pbest}. At 0.25 the model reported {T['0.25']['all']['false']} false boxes; at {best} it reported {T[best]['all']['false']}, and recall moved from {T['0.25']['all']['recall']:.3f} to {T[best]['all']['recall']:.3f}.

## Which number should decide

It depends on what a mistake costs.

- If every alert goes to a person who has to check it, false boxes are the cost. A higher threshold such as 0.5 gave precision {T['0.5']['all']['precision']:.3f} with recall {T['0.5']['all']['recall']:.3f}.
- If a miss is the expensive mistake, go lower and filter alerts in time instead, for example requiring the same finding over several frames. See [designing alert rules](post:designing-alert-rules).
- If you only need a summary count, F1 is a fair starting point.

A single threshold for all labels is often wrong. In this dataset the no-helmet label has far fewer training examples than the others, and its scores are much weaker, so it deserves its own threshold and its own check. A confidence score is also not a probability; see [why detector confidence is not a probability](post:detector-confidence-is-not-a-probability).

## What to do with it

1. Score your model on a labelled set from your own cameras.
2. Print this table for each label.
3. Pick the threshold from the cost of the two mistakes, then write down why.
4. Repeat after every retraining, because the scores shift.

For what the threshold does to speed, see [confidence threshold and NMS cost](post:yolo-confidence-threshold-nms-cost).

## Limits

These are photos, not video, and {base['images']} of them. The best threshold for your site will differ, which is the point of the exercise.

{RUN}

## Summary

0.25 is where Ultralytics starts, not where you have to stay. For this model F1 peaked at {best}.
""")
