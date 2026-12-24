---
title: "What Is Computer Vision? Explained Simply With Everyday Examples"
description: "What is computer vision? A plain-English guide with everyday examples: how computers learn to see, what they can and cannot do, and how to try it yourself for free."
category: "YOLO and Detection Basics"
date: 2027-01-16
updated: 2026-12-25
tags: [computer-vision, basics, beginners, ai, explained]
---

Your phone unlocks when it sees your face. A parking barrier opens when it reads a number plate. A shop knows how many people walked in today. All of this is **computer vision**: teaching a computer to understand pictures and video. Counting people is explained step by step in [how cameras count people](post:how-do-cameras-count-people-step-by-step).

You do not need maths or coding to follow this post. Grab a coffee.

## How does a computer "see"?

A computer does not see a dog. It sees a grid of numbers. Every tiny dot (pixel) in a photo is a few numbers saying how red, green and blue it is. A normal photo is millions of those numbers. A video is that grid again, many times a second.

Computer vision is the trick of turning that wall of numbers into an answer like "this is a dog" or "there are three people here".

## How does it learn?

Think about teaching a child what a cat is. You do not explain whiskers and fur. You point at cats until the child gets it.

A computer learns the same way, just with far more examples. People label thousands of photos ("cat", "not a cat"), the computer guesses, checks its guess against the label, and adjusts. After many rounds it gets good at spotting cats it has never seen. That process is called **training**.

A little more detail, still without maths. The model starts with settings (called weights) that are basically random, so its first guesses are poor. For each image it compares its guess with the label and measures how wrong it was. Then it nudges millions of weights a tiny amount in the direction that would have made the guess less wrong. It repeats this over the whole set of images many times. Nobody writes a rule such as "cats have pointy ears". The model finds patterns that work on its own, which is why it can also pick up patterns you did not intend, such as "cats are on sofas".

If you want to see it for real, [How to Train YOLO on a Custom Dataset](post:train-yolo-on-a-custom-dataset) walks through it. You rarely start from nothing, though. Most people start with a model that is already trained on a large public dataset and adapt it, as in [Fine-Tuning YOLO](post:fine-tuning-yolo-transfer-learning).

## What it needs: data, labels and compute

- **Data:** pictures or video that look like the place where the system will run. A model trained on bright shop footage will struggle in a dim car park. [How Many Images Do You Need?](post:how-many-images-do-you-need) gives a realistic idea of the amounts.
- **Labels:** someone has to mark what is in each picture, for example by drawing a box around each person. This is slow and is often the biggest cost. Careless labels teach the model careless habits, see [Annotation Mistakes That Hurt Models](post:annotation-mistakes-that-hurt-models).
- **Compute:** training needs a lot of arithmetic, which is why people use a GPU. A free notebook service can be enough for a small project, see [Train on Google Colab](post:train-on-google-colab). Running a trained model is much cheaper than training it, and a laptop CPU can do it, just not very fast. I measured one case in [How Many FPS Does YOLO Get on a CPU?](post:yolo-cpu-fps-measured-on-a-laptop).

## The jobs you will hear about

- **Classification:** what is in this picture? One answer for the whole image.
- **Detection:** where are the things? It draws a box around each one. [What Is YOLO?](post:what-is-yolo) explains the popular tool for this.
- **Segmentation:** which exact pixels belong to the thing, not just a box. The outline is more precise, and the model costs more to label and run.
- **Tracking:** which box is the same person from one video frame to the next? See [ByteTrack explained](post:object-tracking-bytetrack-explained). In Ultralytics, tracking is a mode that works on top of detection and similar models, not a separate kind of model. This is from the [Ultralytics tasks documentation](https://docs.ultralytics.com/tasks/).
- **Pose estimation:** where are the body joints, such as the wrist and elbow? See [Pose Estimation for Behaviour](post:pose-estimation-for-behaviour).
- **OCR:** reading text, such as a number plate or a label. See [OCR in Video Pipelines](post:ocr-in-video-pipelines).

The Ultralytics documentation lists detect, segment, classify, pose and oriented bounding boxes (rotated boxes for things like ships seen from above) as its main tasks. [Classification vs Detection vs Segmentation](post:classification-vs-detection-vs-segmentation) compares the first three in more detail.

Most real projects combine a few of these. Counting people through a door is detection plus tracking plus a line to cross.

## Where you meet it every day

- Face unlock and photo apps that group pictures by person
- Self-checkout and shop footfall counters
- Traffic cameras counting cars
- Factory cameras spotting a damaged bottle
- Medical scans that highlight something a doctor should look at

## Where it fails

This part matters, because the demos always look perfect.

- **Bad light:** night, glare and shadows confuse it.
- **Things it has not seen:** train it on daytime cars and it struggles at night. [Customer Footage Does Not Match the Demo](post:customer-footage-does-not-match-the-demo) is about exactly this.
- **Crowds and small objects:** people hiding behind each other are easy to miss, and a person who is only a few pixels tall may not be found at all.
- **Confidence is not truth:** a model saying "95% sure" can still be wrong. [Detector Confidence Is Not a Probability](post:detector-confidence-is-not-a-probability) explains why.
- **Flattering tests:** if you test on images the model has already seen, the score looks great and means little. See [Why Your Test Set Flatters You](post:why-your-test-set-flatters-you).
- **Drift:** a system that worked in March can get worse in October because the scene, the camera or the weather changed.

A good computer vision system is tested on messy, real footage, not just clean examples. It is also normal for it to make mistakes, so plan for what happens when it does.

## A short, honest way to try it

Here is a path that does not need much, and does not pretend it will be quick.

1. **Look first.** Open the free [CV Test Bench demo](https://mhmasum.dev/cv-test-bench/) in your browser. It runs without an install and nothing is uploaded. Watch detection and counting on the sample clips and notice where they go wrong.
2. **Run a pretrained model.** Set up Python and try [YOLO Object Detection in Python: A Beginner Tutorial](post:yolo-object-detection-in-python-beginner-tutorial) on your own photos. You do not need to train anything for this.
3. **Build one small thing.** [Count People With YOLO and OpenCV](post:count-people-with-yolo-and-opencv-beginner-guide) is a good first project. [Computer Vision Project Ideas for Beginners](post:computer-vision-project-ideas-for-beginners) has others.
4. **Test it on footage from the real place.** Count a short clip by hand and compare. This step teaches more than the other three together.
5. **Only then train your own.** If the pretrained model misses things that matter to you, collect and label your own images and fine-tune.

Expect the first working version to take a weekend, and a version you would trust in a real shop to take much longer. Short explainers are on the [Easiest Tech YouTube channel](https://www.youtube.com/@easiesttech6875).

## The short version

Computer vision turns pictures into answers. Computers learn it from labelled examples, they need data, labels and compute, and they do a handful of main jobs (classify, detect, segment, track, estimate pose, read text). They fail in the same places people do: bad light, crowds and surprises. Start small, test on real footage, and you can build something useful sooner than you think.
