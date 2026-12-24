---
title: "Does a Low Confidence Threshold Slow YOLO Down? NMS Cost Measured"
description: "I lowered the YOLO11s confidence threshold from 0.5 to 0.001 on a CPU. Boxes went from 5 to 94, but postprocessing stayed near 1.5 ms of about 125 ms."
category: "Edge Hardware and Deployment"
date: 2026-12-30
tags: [yolo, cpu, benchmark, nms, confidence-threshold, postprocessing, latency]
---

A common worry goes like this: "If I lower the confidence threshold, the detector keeps more boxes, non-maximum suppression (NMS) has more work to do, and the whole thing gets slow." It sounds reasonable. So I measured it. On my laptop CPU, the answer for this model and this image is no. Postprocessing was about 1 percent of the frame time, even at a threshold of 0.001.

That does not mean the threshold is free in every situation, and I will say where it could matter. But speed should not be the reason you raise your threshold.

## What I measured

- **Machine:** AMD Ryzen 5 4600H laptop, 6 cores and 12 threads, Windows 11, CPU only (the laptop's RTX 3050 was not used). I used the laptop for other things during the run, so absolute times drift between experiments. The same YOLO11s forward pass measured about 122 ms in one experiment and about 147 to 155 ms in others. Trust ratios and shapes more than single numbers.
- **Software:** Ultralytics 8.4.214, PyTorch 2.14.1 (CPU), OpenCV 5.0.0. This test uses PyTorch through Ultralytics, not ONNX Runtime.
- **Model:** YOLO11s, stock weights, `imgsz=640`, `device="cpu"`.
- **Image:** the single picture bus.jpg, predicted again and again.
- **Method:** for each confidence value (0.5, 0.25, 0.1, 0.01, 0.001), 5 warm-up predictions and then 40 timed ones. I read the timings Ultralytics reports on each result. The Ultralytics [predict documentation](https://docs.ultralytics.com/modes/predict/) describes the `speed` dictionary as "a dictionary of preprocess, inference, and postprocess speeds in milliseconds per image". I report the median postprocess time, the slowest of the 40 runs, the median inference time, and the median number of boxes returned.

One thing I did not separate: the "postprocess" figure is what Ultralytics measures for everything after the network, which includes NMS but may include other steps too. So it is an upper bound on the NMS cost itself.

## Results

![Bar chart of median postprocess time for YOLO11s at confidence 0.5, 0.25, 0.1, 0.01 and 0.001: 1.51, 1.37, 1.35, 1.50 and 1.75 ms. Dots mark the slowest of 40 runs: 3.98, 4.08, 6.61, 2.53 and 2.44 ms. Labels under each bar give the box count (5, 5, 5, 25, 94) and the median inference time (124, 125, 128, 125, 126 ms).](img:yolo-confidence-threshold-nms-cost.png "Median of 40 predictions on bus.jpg per threshold. One laptop, one image, one model.")

| Confidence | Boxes (median) | Postprocess median (ms) | Postprocess slowest (ms) | Inference median (ms) | Postprocess as share of inference |
|---|---|---|---|---|---|
| 0.5 | 5 | 1.51 | 3.98 | 123.8 | 1.2% |
| 0.25 | 5 | 1.37 | 4.08 | 124.8 | 1.1% |
| 0.1 | 5 | 1.35 | 6.61 | 127.8 | 1.1% |
| 0.01 | 25 | 1.50 | 2.53 | 125.0 | 1.2% |
| 0.001 | 94 | 1.75 | 2.44 | 126.1 | 1.4% |

The percentages are postprocess median divided by inference median, for example 1.51 divided by 123.8 is 1.2 percent.

## What it shows

**The cost is real but tiny.** Going from 5 boxes to 94 boxes moved the median postprocess time from about 1.4 ms to 1.75 ms. Comparing the extremes in the table, 1.75 divided by 1.35 is 1.3, so about 30 percent more postprocessing time, which is 0.4 ms in absolute terms.

**Inference did not change.** The network does the same work whatever the threshold is, and the medians (123.8 to 127.8 ms) differ by amounts I would expect from noise on a busy laptop. The threshold is applied after the forward pass, which is why the result looks the way it does. Lowering it cannot make the network itself slower.

**The one big number is a spike, not a trend.** At 0.1 the slowest postprocess was 6.61 ms, yet at 0.001, with 94 boxes, it was 2.44 ms. If the cost grew with box count, the slowest run would not be larger at the middle value. This looks like occasional noise from other programs. I did not investigate it further.

**Where the time goes.** The frame is dominated by the forward pass. If you want to make a CPU pipeline faster, the model size, input size and threads matter far more. See [how many FPS YOLO gets on a CPU](post:yolo-cpu-fps-measured-on-a-laptop) for where the time per frame goes.

## What to do with this

- **Pick the threshold for accuracy reasons.** Choose it from the precision-recall trade-off on your own data, as in [confidence thresholds: tuning a detector to cut false alarms](post:confidence-threshold-tuning). Speed is not a good reason to raise it, based on this test.
- **Keep the low-score boxes if you need them.** For evaluation, a very low threshold is the usual way to compute mAP, because the precision-recall curve needs the low-scoring boxes too. The idea is explained in [mAP, precision and recall](post:map-precision-recall-explained). This test suggests that cost is not a reason to avoid it.
- **Know what NMS does.** It removes overlapping boxes of the same object using an IoU threshold; see [IoU and NMS explained](post:iou-and-nms-explained). The `iou` and `max_det` options in the Ultralytics docs also limit how many boxes survive.
- **Remember what the number does not cover.** A low threshold produces many low-quality boxes. Your tracker, alert logic or database writes then have more to handle, and that cost is not in this test. Measure the full loop, as described in [measuring FPS and latency correctly](post:measuring-fps-and-latency-correctly).
- **Related timing tests:** [how many CPU threads YOLO needs](post:yolo-cpu-threads-how-many) and [what the preprocessing steps cost](post:yolo-preprocessing-cost-resize-and-decode) show other parts of the frame budget.

## Limits of this test

- **One image.** bus.jpg is a fairly simple scene with 5 boxes at the usual threshold. A crowded scene, with hundreds of overlapping candidates, might behave differently. I did not test one.
- **Even at 0.001 only 94 boxes were returned.** A busier scene could push NMS much higher. I did not test that.
- **PyTorch only.** Exported models (ONNX, OpenVINO and so on) may do NMS in different code, and in some exports it is part of the model graph. I did not time those.
- **The postprocess figure may include steps other than NMS**, as noted above.
- **One laptop, other programs running.** Single milliseconds near 1 to 2 ms are within the noise of a busy machine. The conclusion rests on the postprocess figure being about 1 percent of the frame at every threshold, not on the small differences between thresholds.

## Run it yourself

The script is [week_suite.py](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/week_suite.py) (the `nms_cost` experiment), and the raw numbers are in the [results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_2026-12-25) as `nms_cost.json`. The core loop is:

```
r = model.predict(img, conf=conf, device="cpu", imgsz=640, verbose=False)[0]
r.speed["postprocess"], r.speed["inference"], len(r.boxes)
```

Use a few of your own images, including your busiest one, to see if your answer matches mine.

## Summary

On a Ryzen 5 4600H with YOLO11s in PyTorch, lowering the confidence threshold from 0.5 to 0.001 raised the number of boxes from 5 to 94 and the median postprocess time from 1.51 to 1.75 ms, while inference stayed near 124 to 128 ms. Postprocessing was about 1 percent of the frame at every setting. Choose the threshold for accuracy, and test your own busiest scene before you assume the same on your data.
