---
title: "10 Computer Vision Project Ideas for Beginners and Students"
description: "Ten computer vision project ideas for beginners and final-year students, with tools, difficulty, what to measure and how to present each one."
category: "Career and Freelancing"
date: 2026-12-04
updated: 2026-12-08
tags: [computer-vision, project-ideas, beginners, final-year-project, yolo, opencv]
---

Most lists of computer vision project ideas stop at the title: "face detection", "object counting", "traffic analysis". The hard part is choosing something small enough to finish and specific enough that you can show it works. This list gives ten projects, what each one teaches, and the one thing to measure so that the result is evidence, not a demo video. If computer vision is new to you, start with [what computer vision is](post:what-is-computer-vision-explained-simply).

If you are still deciding whether to learn this field at all, read [Computer Vision Engineer Roadmap](post:computer-vision-engineer-roadmap) first. If you want the finished project to help you find clients, pair this with [Build a Computer Vision Portfolio That Gets Clients](post:computer-vision-portfolio-that-gets-clients).

## How to pick a project

- **Pick one input you can collect yourself.** A phone clip of your street, desk or kitchen is enough. Public datasets are fine, but a project on your own footage shows more.
- **Pick one measurable claim.** "Counts people through a door with fewer than 5 percent errors on 20 clips" is a claim. "Detects people" is not.
- **Keep the scope to two weeks.** A narrow project you finish beats a broad one you abandon.

## Ten project ideas

| # | Project | Level | Main tools | What to measure |
|---|---|---|---|---|
| 1 | Custom object detector for one object type (tools, fruit, parcels) | Beginner | YOLO, a labelling tool | Precision and recall on a held-out set |
| 2 | People counter at a door or line | Beginner | Detector plus tracker | Count error against a manual count |
| 3 | Zone alert: someone enters a marked area | Beginner | Detector, polygon check | False alarms per hour |
| 4 | Dwell time at a shelf or desk | Intermediate | Tracker, zones | Visit duration error on clips you time by hand |
| 5 | Parking space occupancy | Intermediate | Detector, fixed regions | Accuracy per space across the day |
| 6 | Helmet or vest check | Intermediate | Two-class detector | Per-class recall in poor light |
| 7 | Edge deployment on a Raspberry Pi or mini PC | Intermediate | ONNX or OpenVINO export | Frames per second and latency |
| 8 | Camera health check (blurred, blocked, moved) | Intermediate | Classical OpenCV | Detection rate on staged faults |
| 9 | Frame sampling and dataset cleaning tool | Intermediate | Python, perceptual hashes | Near-duplicates removed |
| 10 | A small web demo that runs in the browser | Advanced | ONNX Runtime Web | Load time and frame rate on a laptop |

## Notes on each idea

**1. Custom detector.** Follow [Train YOLO on a Custom Dataset: A Step-by-Step Guide](post:train-yolo-on-a-custom-dataset). The lesson is the dataset, not the model: labelling quality and splitting correctly matter more than the architecture. Keep near-identical frames out of the test set, as explained in [Why Your Test Set Flatters You](post:why-your-test-set-flatters-you).

**2. People counter.** A line crossing check on tracked IDs is the core. [People Counting with Line Crossing: A Practical Tutorial](post:people-counting-line-crossing) covers it. The trap is double counting, covered in [Tracker ID Switches and Double Counting: Diagnosing Count Errors](post:tracker-id-switches-and-double-counting).

**3. Zone alert.** The same tracker with a polygon instead of a line. See [Zone Intrusion and Dwell Time Alerts in Video Analytics](post:zone-intrusion-and-dwell-time). Report false alarms per hour, not accuracy.

**4. Dwell time.** Defining a "visit" is harder than it looks; [Dwell Time in Video Analytics: How to Measure It and Why Numbers Mislead](post:dwell-time-in-video-analytics) explains the choices and how to report the number.

**5. Parking occupancy.** Mark each space as a fixed region and test whether a detected vehicle covers it. It teaches you how lighting and shadows change a result across a day.

**6. Helmet or vest check.** A good first look at class imbalance and small objects. Check how many pixels a helmet covers at your camera distance using [Pixels on Target: How Far Can a Camera Detect, and Which Lens Do You Need?](post:how-many-pixels-on-target-camera-distance-and-lens).

**7. Edge deployment.** Export the model and time it on real hardware. Start with [Export YOLO to ONNX and Run It with ONNX Runtime](post:export-yolo-to-onnx), then compare runtimes using [ONNX vs OpenVINO: What Each One Is and Which to Use for Detection](post:onnx-vs-openvino) and [Measuring FPS and Latency Correctly](post:measuring-fps-and-latency-correctly). This is the project that separates tutorial followers from people who can ship.

**8. Camera health check.** No deep learning needed: variance of the Laplacian for blur, a reference-frame comparison for a moved camera. See [Detecting a Dirty, Blocked or Moved Camera Automatically](post:detect-dirty-blocked-moved-camera).

**9. Dataset tooling.** Hash frames, drop near-duplicates, and split by video, not by frame. Small, useful and rare in portfolios.

**10. Browser demo.** Run a small detector fully in the page with [Running Object Detection in the Browser with ONNX Runtime Web](post:onnx-runtime-web-in-the-browser). A link a recruiter can click beats a screenshot.

## How to present a project

1. A one-paragraph problem statement in plain language.
2. The data: how many clips or images, where they came from, how you split them.
3. The one metric you chose and the result, with the cases that failed shown honestly.
4. A short video (20 to 30 seconds) and a repository with a README that lets someone run it.
5. A list of what you would do next.

Failures shown with a reason read as engineering. Hidden failures read as a demo.

## Final-year project tips

- Agree the scope and the metric with your supervisor in the first week, so the evaluation is not invented at the end.
- Keep a log of experiments: what you changed, what moved. It becomes your methods chapter.
- Prefer one project taken to a measured result over three half-finished ones.

## Summary

Choose a small project on footage you can collect, decide the number you will report before you build, and show failures alongside successes. Projects 2, 3 and 7 are a strong starting trio: they cover detection, tracking, rules and deployment, which is the full path from video to a working system.
