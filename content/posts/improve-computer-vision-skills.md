---
title: "How to Improve Computer Vision Skills: 7 Habits That Work"
description: "Finished the courses and still feel stuck? Seven habits that build real computer vision skills: your own data, failure review, reading library code and more."
category: "Career and Freelancing"
date: 2026-11-29
updated: 2026-12-08
tags: [career, learning, computer-vision, skills, practice]
---

There is a point where another course stops helping. You can train a detector by following a notebook, you know what mAP is, and you still do not feel able to take a vague problem and deliver something that works. That gap is normal, and more tutorials will not close it. Tutorials remove exactly the parts of the job that build skill: the unclear goal, the messy data and the result that is wrong for no obvious reason.

These are the habits that moved me forward, in roughly the order I would try them. If you are still choosing what to study first, read [Computer Vision Engineer Roadmap: What to Learn First](post:computer-vision-engineer-roadmap) before this.

## 1. Do one small project on data you collected yourself

Public datasets are clean, balanced and already split. Your own data is none of those, and dealing with that is the skill.

Pick something you can film or photograph in an afternoon: cars passing your window, items on a desk, people entering a room. Collect a few hundred images, label them yourself, train, and test on footage from a different day. You will meet every real problem in miniature: what counts as an object, how to label a half-hidden one, why the model that scored well fails when the light changes.

Labelling a few hundred images by hand is tedious and worth it once. It changes how you read every dataset afterwards. See [Annotation Mistakes That Quietly Ruin Your Model](post:annotation-mistakes-that-hurt-models).

## 2. Look at failures, not at the score

Beginners retrain when the number is low. Practitioners open the images.

After each training run, collect the worst results: missed objects, false detections, boxes in the wrong place. Sort them into groups by cause. Usually two or three causes account for most of the errors, and they are rarely about the model. Small objects, one camera angle missing from the training set, a class that was labelled two different ways.

This one habit will improve your results faster than any change of architecture. It also gives you something concrete to say when a client asks why the system missed an event. [What mAP Hides: Seven Things a Single Score Won't Tell You](post:what-map-hides) explains why the single number is not enough.

![A loop of four steps: train, look at the failures, group them by cause, fix the data or the setup, then train again. A note says most gains come from the third and fourth steps.](img:improve-computer-vision-skills-loop.png "Improvement comes from the loop, and most of it from the steps that do not involve the model.")

## 3. Read the code of the library you use

At some point the documentation runs out and the only answer is in the source. Being comfortable there is a large part of what separates someone who uses a library from someone who can fix a problem with it. Engineers coming from other software work may find [what carries over to computer vision](post:computer-vision-for-software-engineers-what-carries-over) a useful companion here.

Start small. Pick one function you call often, such as the one that loads labels or applies non-maximum suppression, and read it until you could explain it. Then follow one call it makes. You do not need to understand the whole project.

Two things happen. You stop being surprised by behaviour that is, in fact, written down in the code. And you start noticing small things that are wrong.

## 4. Fix one small thing upstream

When you find one of those small things, report it or fix it. My first contributions to vision libraries were not clever. They were a wrong edge case, a file read with the wrong encoding, a parser that crashed on a blank line.

What you learn has little to do with the size of the fix:

- how to reproduce a bug in the smallest possible example,
- how to write a test that fails before your change and passes after,
- how to explain a change to a maintainer who has never heard of you,
- how to take a review without arguing.

Those are the same skills a paying project needs. A merged fix is also evidence that someone else checked your work, which a personal project cannot give you.

## 5. Reproduce a number

Take a result someone else reported, such as the accuracy of a small model on a public dataset, and try to get the same figure yourself. It is harder than it sounds. Image size, confidence threshold, the exact split and the version of the evaluation tool all move the result.

Getting within a small margin, and understanding the reasons for the rest, teaches you how fragile comparisons are. After that you will read benchmark tables differently, and you will write down your own settings without being asked. [Comparing Two Detectors Fairly](post:comparing-two-detectors-fairly) covers the method.

## 6. Run it under a real constraint

A model in a notebook has no constraints. Give yours one: it must run on a Raspberry Pi, or on a CPU with no GPU, or on a live camera stream for a full day without stopping.

Constraints force you to learn the parts that tutorials skip: export formats, measuring speed honestly, what happens when the camera drops its connection, memory that grows slowly until the process dies. This is where most of the work is on a real deployment, and very few learners practise it. Try [Running YOLO on a Raspberry Pi 5](post:yolo-on-raspberry-pi-5) or [Handling RTSP Dropouts: Reconnects and Health Checks](post:handling-rtsp-dropouts-and-reconnects).

## 7. Write down what you found

After each project, write a page: what the goal was, what you tried, what the numbers were, what failed and why. Do it even if nobody reads it.

Writing exposes what you do not understand. If you cannot explain why the second model was better, you do not yet know. A set of these write-ups also becomes a portfolio that shows how you think, which is what a client or employer is trying to find out. See [A Computer Vision Portfolio That Gets Clients](post:computer-vision-portfolio-that-gets-clients).

## What I would skip

- **Collecting certificates.** One finished project with honest results says more than five course badges.
- **Chasing each new model release.** Know what changed and when it matters. You do not need to retrain everything every few months.
- **Starting with a huge project.** A small thing finished teaches more than a large thing abandoned.
- **Tuning hyperparameters early.** Fix the data first. It is almost always the bigger gain.

## A plan for the next month

- Week 1: collect and label a small dataset of your own. Train a baseline.
- Week 2: review failures, group them, fix the top cause, retrain.
- Week 3: export the model and run it under one real constraint. Measure speed properly.
- Week 4: write it up. Along the way, read one function in the library you used, and note anything that looks wrong.

Then do it again with a different problem. Skill in this field comes from the number of times you have been round that loop, not from the number of hours of video you have watched.

For practice material, see [project ideas](post:computer-vision-project-ideas-for-beginners) and [books and courses](post:books-and-courses-for-computer-vision).

Primary reference: [GitHub Docs: contributing to a project](https://docs.github.com/en/get-started/exploring-projects-on-github/contributing-to-a-project).
