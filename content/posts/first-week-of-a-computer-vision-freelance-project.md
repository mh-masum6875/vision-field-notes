---
title: "Computer Vision Tips for Freelancers: Your First Week on a New Project"
description: "A practical first-week plan for freelance computer vision work: get real footage, agree the target, build a quick baseline and report back before you train anything big."
category: "Career and Freelancing"
date: 2026-11-30
tags: [freelancing, project-planning, data, clients, workflow]
---

Most freelance computer vision projects go wrong in the first week, not the last. The model is rarely the problem. The problem is that the footage is not what the client described, the success target was never written down, or the first demo was built on easy examples that do not look like the real site.

This is the order I would follow in week one. It is built around one idea: find the expensive surprises while they are still cheap. If you are still deciding whether to freelance at all, start with [Freelancing in Computer Vision](post:freelancing-in-computer-vision).

## Day 1: get real footage, not a sample reel

Ask for footage from the actual cameras, at the actual times of day the system will run. A clip the client filmed on a phone to "show you what it looks like" is not the same thing. Cameras differ in angle, height, lens, compression and lighting, and the model will see all of that.

Ask for:

- A few hours of recording from each camera type, including night or the darkest period.
- A note on what each camera is meant to see and where the events happen.
- Any past incidents or examples the client cares about, even if they are rare.

Then look at it yourself. Scrub through the video by hand before writing any code. Notice where people actually stand, what blocks the view, what the glare does at certain hours. Nothing you build later will replace this hour of watching. The article on [customer footage that does not match the demo](post:customer-footage-does-not-match-the-demo) describes how often this check changes the plan.

## Day 2: write the target down

Agree, in writing, what "works" means. Not "high accuracy", but a statement a client and an engineer would both read the same way: which events must be caught, what counts as a false alarm, and how it will be checked.

A good target names a test set both sides approve and the errors that matter more than others. Missing a real event usually costs more than a false alert, or the other way round, and the client should say which. The full method is in [Agree a Measurable Target with a Client](post:agree-a-measurable-target-with-a-client).

If the client cannot say what success looks like, that is a finding, not an obstacle. Put it in your notes. It affects the price.

## Day 3: set aside a test set before you touch the model

Pick a slice of the footage and leave it alone. Choose it to cover the hard conditions: night, rain, crowds, the awkward camera. Keep it out of training. Label it carefully, because everything you report later is measured on it.

This single habit protects you from the most common freelance trap: a demo that looks great on the frames you trained on and falls apart on the first new camera. A fixed set of clips you can re-run after every change is what the post on [building a replay set](post:building-a-replay-set) is about.

## Day 4: build the dullest baseline that could work

Use a pretrained detector with default settings on your test clips. Do not fine-tune yet. The point is to learn what the problem actually looks like:

- Which classes does it find without any help?
- Where does it fail: small objects, low light, one camera angle?
- Are the failures a model issue, or a camera and lighting issue that no model will fix?

Save a handful of failure images with notes. They become your evidence later, for the client and for yourself.

This is also where you learn whether fine-tuning is needed at all. If you do need it, see [Train YOLO on a Custom Dataset](post:train-yolo-on-a-custom-dataset).

## Day 5: report back, with the surprises first

End the week with a short update to the client. Do not send a polished demo. Send what you learned:

1. What the footage showed and what it means for the plan.
2. The target as you understand it, for them to confirm.
3. What the baseline got right and wrong, with a few real examples.
4. The risks you now see, and what would reduce them (a better camera angle, more lighting, more labelled examples).
5. A revised estimate, if what you found changes the work.

Putting bad news early is not a weakness. It is the part of the job clients value most, and it protects your reputation if the original idea turns out to be harder than it sounded. For estimating the work itself, see [Estimating a Computer Vision Project](post:estimating-a-computer-vision-project).

![A five-day plan: day 1 get real footage, day 2 write the target down, day 3 set aside a test set, day 4 run a plain baseline, day 5 report back with surprises first.](img:first-week-of-a-computer-vision-freelance-project-five-days.png "Caption: Each day removes one kind of surprise before you spend time on training.")

## Things to avoid in week one

- **Training a large model before you have seen the footage.** You may be solving the wrong problem.
- **Promising a number before the test set exists.** Any figure you quote now is a guess the client will remember.
- **Tuning on the test set.** Once you adjust things to improve its score, it stops telling you the truth.
- **Hiding a weak result.** A baseline that fails on night footage is useful news on day 4 and an emergency on day 40.

## Checklist

- [ ] Real footage from every camera, including the hardest time of day
- [ ] You have watched it yourself
- [ ] Success target written down and confirmed by the client
- [ ] Test set chosen, labelled and kept out of training
- [ ] Baseline run with failure examples saved
- [ ] First report sent, with risks and any change to the estimate

## Next steps

If a client asks for a site visit before quoting, [site surveys before promising results](post:site-surveys-before-promising-results) explains what to check. When you are ready to find the next client, read [build a computer vision portfolio that gets clients](post:computer-vision-portfolio-that-gets-clients).
