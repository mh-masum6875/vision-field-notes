---
title: "PoE vs Wi-Fi IP Cameras for Video Analytics: What Works"
description: "PoE or Wi-Fi for IP cameras running video analytics? Compare power, bandwidth, latency, range, install effort and cost, with a checklist for choosing."
category: "Edge Hardware and Deployment"
date: 2026-12-26
tags: [poe, wifi, ip-cameras, video-analytics, rtsp, deployment]
---

When a client asks whether they can use Wi-Fi cameras for analytics, the honest answer is "sometimes". Wi-Fi cameras are fine for watching a clip after the fact. Analytics is harder on the link, because a detector wants a steady stream of clean frames, and a gap in the stream is a gap in what you can detect.

This article compares Power over Ethernet (PoE) and Wi-Fi cameras for video analytics, and ends with a checklist you can use on a site visit. I am not quoting prices or throughput figures, because both vary a lot by site and by product. Measure on the actual site instead.

## Power and data on one cable

A PoE camera gets its power and its network connection through a single Ethernet cable from a PoE switch or injector. There is no power adapter to place near the camera, no socket to find on a pole or ceiling void, and one cable to test.

A Wi-Fi camera removes only the data cable. It still needs power, so it needs a socket or a battery or a solar setup nearby. "Wireless" is a slightly misleading label, since you still run or find a power cable. On many sites the power run is the hard part, so the saving is smaller than people expect.

If you do use PoE, check the budget. The switch has a total power limit as well as a per-port one, and cameras with heaters, IR lights or motorised zoom draw more than basic ones. [Edge AI Device Power Supply: How to Size It So the Box Doesn't Reboot](post:size-a-power-supply-for-an-edge-ai-device) covers PoE classes and budgets in more detail.

## Bandwidth and bitrate

Analytics works best on a stream that is consistent. A wired link gives you a fixed, dedicated path: the camera sends at its configured bitrate and the switch carries it.

Wi-Fi is shared. Every camera, phone and laptop on the same channel competes for airtime, and the available speed changes with distance, walls, interference from neighbouring networks and what other devices are doing. A link that handled one camera in the morning can struggle in the afternoon.

You control the load with bitrate, resolution and frame rate. Higher settings give the detector more detail, but they also stress a weak link and fill storage. Heavy compression helps the link and hurts detection, as covered in [What Video Compression Does to Your Detector](post:video-compression-and-detection-accuracy). Work out the frame rate you actually need first with [How Many Frames per Second Does Your Analytics Need?](post:how-many-fps-does-analytics-need).

## Latency and dropouts

This is where the two differ most for analytics.

A wired camera tends to deliver frames at an even pace. Wi-Fi adds jitter: frames arrive late, in bursts, or not at all while the radio retries. For a tracker, a burst after a pause looks like objects jumping, and that can cause ID switches and double counts. For alerting, late frames mean late alerts.

Dropouts matter just as much. Wi-Fi cameras disconnect, roam between access points, or lose the link entirely when something moves in front of the signal. Your software has to notice and recover. Whichever you choose, build the reconnect logic described in [Handling RTSP Dropouts: Reconnects and Health Checks](post:handling-rtsp-dropouts-and-reconnects). Wired cameras need it too, but they will use it far less often.

## Range

Ethernet has a standard maximum run of 100 metres from the switch to the camera, including patch cables. That is usually enough for a building, and an extender or an intermediate switch can reach further. Check the specification of the exact switch and camera you use, since long runs on thin or cheap cable can fail before that limit.

Wi-Fi range depends on the environment more than the number on the box. Brick, concrete, metal shelving and glass cut the signal, and outdoor distance is shorter than the spec sheet suggests once there is rain, foliage or a vehicle in the way. You will often need a closer access point or a bridge, which brings back some of the cabling you were trying to avoid.

## Installation

PoE costs more effort on day one. Cables have to be pulled through ceilings and walls, terminated or bought pre-made, and tested. In a finished building that can be the main expense and may need permission from the landlord.

Wi-Fi is faster to put up, which is why it appeals for temporary installs, rentals and sites where drilling is not allowed. The cost comes later, in troubleshooting and in cameras that need a visit when the signal changes.

A site survey settles most of this. If you do not yet have a routine for it, use [Site Surveys: What to Check Before Promising a Result](post:site-surveys-before-promising-results).

## Cost reasoning

I will not put numbers on it, but the shape of the comparison is stable.

- **Wi-Fi saves** data cabling labour and, sometimes, a PoE switch.
- **Wi-Fi adds** access points sized for video, power supplies at every camera, and the time spent chasing intermittent faults.
- **PoE costs** more upfront for cable and a PoE-capable switch, but there is one cable, one switch to back up with a UPS, and fewer unexplained problems.

Compare the cost over a year or two, including call-outs, not just the install day. A camera that needs a technician every few weeks is not cheaper. Ask suppliers for current quotes for your own site.

## Substream vs mainstream for analytics

Most IP cameras offer a high-resolution mainstream and a lower-resolution substream. Analytics rarely needs the full mainstream, because the model resizes the frame anyway. Running the detector on the substream reduces network load, decoding cost and CPU use, and that helps a lot on Wi-Fi.

The trade-off is detail. Small or distant objects can disappear at low resolution. [Main Stream or Substream: Choosing Resolution and Bitrate for Analytics](post:main-stream-or-substream-for-analytics) shows how to decide, and [Pixels on Target: How Far Can a Camera Detect, and Which Lens Do You Need?](post:how-many-pixels-on-target-camera-distance-and-lens) helps you check whether the substream still gives enough pixels.

## Camera placement

Placement can matter more than the link type. Mount at a height and angle that fit your use case, keep strong backlight and glare out of the frame, and avoid views where the object sits at the edge of the image. Fixed focal-length lenses are simpler than zoom for analytics. Also think about day and night: the IR filter switch changes the image in ways your model may not like, as explained in [Day/Night Switching: Why Detections Change When the IR Filter Flips](post:day-night-switching-ir-cut-filter). For camera choice more generally, see [Choosing a Camera for Computer Vision Projects](post:best-cameras-for-computer-vision).

Physical placement also decides the wireless result. A camera that has a clear line to the access point in the survey may not have it once furniture or stock is moved.

## When Wi-Fi is acceptable

I would accept Wi-Fi when most of these are true:

- The analytics is forgiving: occupancy over minutes, snapshots on motion, not frame-accurate counting or fast tracking.
- Only a few cameras share the link, and a dedicated access point serves them.
- The signal was measured at the final camera position, at the busiest time of day.
- The substream is used for analytics, with a modest frame rate.
- Software handles dropouts, and a missed period is tolerable to the client.
- The install is temporary, or cabling is not possible.

If a missed event has a real cost, such as safety or intrusion alerts, use wired.

## Decision checklist

- [ ] What does a missed or late frame cost the client?
- [ ] Is cabling physically and contractually possible?
- [ ] PoE switch total budget checked against all cameras, including heaters and IR
- [ ] Cable runs under the stated maximum length
- [ ] Wi-Fi signal measured at each camera position at peak hours
- [ ] Number of cameras per access point is realistic
- [ ] Substream tested for enough pixels on target
- [ ] Reconnect and health-check logic in place and tested by unplugging
- [ ] A short soak test completed on the real link before sign-off
- [ ] Fault plan written down: who goes on site, and how quickly

[A Pre-Deployment Testing Checklist for Vision Models](post:pre-deployment-testing-checklist) is a good companion for the final test.

## Try it yourself

You can try detection on your own footage with the free demo at [mhmasum.dev/cv-test-bench](https://mhmasum.dev/cv-test-bench/). I also share practical walkthroughs on the [Easiest Tech YouTube channel](https://www.youtube.com/@easiesttech6875).
