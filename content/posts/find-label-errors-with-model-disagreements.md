---
title: "Find Label Errors in a Detection Dataset Using Your Model"
description: "Run your trained detector over your own labels and review only where they disagree: a short method for finding missing, wrong and loose boxes."
category: "Datasets and Training"
date: 2026-12-02
updated: 2026-12-08
tags: [label-noise, dataset-quality, annotation, object-detection, data-cleaning]
---

Every labelled detection dataset has some wrong labels. Reading all of them is not realistic once you have a few thousand images. A cheaper approach is to let a model point at the places worth reading.

The idea is simple. Train a detector on your data, run it over the same images, and compare its predictions with the human labels. Where they agree, leave it alone. Where a confident prediction and a label disagree, one of them is wrong, and a person should look. This turns "check everything" into "check the few hundred boxes most likely to be errors".

For the general list of mistakes, see [Annotation Mistakes That Quietly Ruin Your Model](post:annotation-mistakes-that-hurt-models). This post covers the audit method.

## The three kinds of disagreement

![Three panels: a prediction with no label, a prediction with a different class than the label, and a label with no prediction](img:find-label-errors-with-model-disagreements-types.png)

- **Prediction with no label.** The model is confident there is an object and no label overlaps it. Usually a missing label. This is the most common finding in crowded scenes and at image edges.
- **Overlap but different class.** The boxes match, the classes do not. Either the label is wrong or the class definitions are blurry, which is a guide problem, not a labelling-speed problem.
- **Label with no prediction.** A box exists and the model finds nothing there. This can be a phantom box, a very loose box, or just a hard object the model has not learned. Treat it as the least reliable of the three.

## The comparison in code

This is a plain IoU match, no library needed. Labels are `(class, x1, y1, x2, y2)` and predictions are `(class, confidence, x1, y1, x2, y2)`.

```python
def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(x2 - x1, 0) * max(y2 - y1, 0)
    area = lambda r: (r[2] - r[0]) * (r[3] - r[1])
    return inter / (area(a) + area(b) - inter + 1e-9)


def review_queue(labels, preds, conf_min=0.6, iou_min=0.5):
    issues, used = [], set()
    for p in sorted(preds, key=lambda p: -p[1]):
        if p[1] < conf_min:
            continue
        best, best_iou = None, 0.0
        for i, l in enumerate(labels):
            v = iou(l[1:], p[2:])
            if v > best_iou:
                best, best_iou = i, v
        if best is None or best_iou < iou_min:
            issues.append(("possible missing label", p[0], p[1]))
        else:
            used.add(best)
            if labels[best][0] != p[0]:
                issues.append(("class disagreement", f"{labels[best][0]} vs {p[0]}", p[1]))
    for i, l in enumerate(labels):
        if i not in used:
            issues.append(("label with no matching prediction", l[0], None))
    return issues
```

I ran this on a toy case with one truck label that the model calls a car, one person label with no prediction, and one confident car prediction with no label. It returned exactly those three items. That only shows the code does what it says; it says nothing about how many real errors your dataset holds. That you only learn by reviewing.

## Avoid the circular trap

If you run the model on the images it trained on, it can memorise a wrong label and agree with it. The errors you most want to find are exactly the ones it can hide. Two ways around this:

1. **Cross-fit.** Split the data into folds, train on all but one, predict on the held-out fold, and repeat. Every image is then judged by a model that never saw it. It costs several training runs, so use a small model.
2. **Use a model trained elsewhere.** A model trained on other data is not biased toward your labels, but it will also disagree with you on class definitions that are specific to your project.

If you can afford only one run, train and check on the same data anyway, but lower your trust: a disagreement is still worth reviewing, and an agreement proves nothing.

## Review the queue, do not auto-fix it

Sort the queue by model confidence, highest first, and look at each item in your annotation tool next to the image. Decide among three outcomes: the label was wrong and gets fixed, the model was wrong and the label stays, or the case is ambiguous and goes into the annotation guide as a rule. The third outcome is the valuable one. If the same ambiguity keeps appearing, [write it into the guide](post:annotation-guide-labellers-can-follow) so the next labeller decides the same way.

Do not let a script rewrite labels from predictions. That is [pseudo-labelling](post:pseudo-labelling-with-a-larger-model), and it copies the model's mistakes into the ground truth.

## Stop when the hit rate drops

Review in batches of fifty. Count how many items in each batch were real label errors. When most of a batch turns out to be correct labels, the queue has stopped paying for itself and you can stop. Write down the numbers you saw (how many reviewed, how many were errors) so the cleaning is reproducible and you can tell a client what was done.

## Re-check the validation set first

If you only have time for part of the dataset, do the validation and test images first. A wrong label there lowers your measured score for a reason that has nothing to do with the model, and you may spend days tuning against it.

## Checklist

- Train a quick model, ideally cross-fitted.
- Compare predictions with labels using IoU and class.
- Review missing labels and class disagreements before phantom boxes.
- Fix labels by hand, and turn repeated ambiguities into guide rules.
- Stop when the share of real errors in a batch is low, and record the counts.
- Clean the validation and test sets first.

Primary reference: [cleanlab object detection tutorial](https://docs.cleanlab.ai/stable/tutorials/object_detection.html).
