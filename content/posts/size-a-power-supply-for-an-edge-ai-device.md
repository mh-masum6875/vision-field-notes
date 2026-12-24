---
title: "Edge AI Device Power Supply: How to Size It Correctly"
description: "How to work out the power supply an edge AI device needs: add up peak loads, leave headroom, check cables and PoE budgets, and test under full load."
category: "Edge Hardware and Deployment"
date: 2026-12-02
updated: 2026-12-08
tags: [power, edge-ai, poe, raspberry-pi, jetson, reliability]
---

A box that runs perfectly on the desk and reboots at the customer's site is very often a power problem. The detector is fine. The supply cannot hold the voltage when the model, the video decoder and the network all peak at the same moment.

<figure style="max-width:315px;margin:1.5rem auto;text-align:center"><iframe width="315" height="560" src="https://www.youtube-nocookie.com/embed/-u0uczviYQo" title="Watch: sizing a power supply for an edge AI box" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border:0;max-width:100%"></iframe><figcaption>Watch: sizing a power supply for an edge AI box. <a href="https://www.youtube.com/@easiesttech6875">More on YouTube</a> or <a href="https://www.facebook.com/easiesttech/">follow Easiest Tech on Facebook</a></figcaption></figure>

This article shows how to size a power supply for an edge AI device, how to check the cable and the PoE budget, and how to test it before you leave the site. For the wider checklist of power, cooling and storage, see [Power, Cooling and Storage for an Edge AI Box](post:power-cooling-storage-edge-ai-box).

## Why detection workloads are hard on a supply

An idle device and a device running inference at full rate draw very different power. Inference loads the CPU, the GPU or accelerator and memory together, and video decoding adds to it. Peaks arrive in short bursts, so a supply that looks fine on a multimeter averaging over a second can still sag for a few milliseconds. The device sees that sag as a brown-out.

So the number that matters is the worst case, not the typical one.

## Step 1: find the peak draw

Do not guess from the board's name. Use these sources in this order:

1. **The vendor's stated requirement.** Most boards publish a recommended supply, for example the official supply for the Raspberry Pi 5 is rated at 5 V and 5 A. Treat that as the minimum for a board with accessories attached.
2. **Measure it.** Put a USB power meter or an inline DC meter between the supply and the device. Run your real pipeline at the real frame rate, with all cameras connected, and note the highest reading over several minutes. Run the stress case too: low light, busy scene, model at full load.
3. **Add what hangs off the board.** USB cameras, an SSD, a cellular modem, a fan and a display all draw from the same supply unless they have their own.

Write the result down as a short table so the next person can check it:

| Load | Peak draw (measured) |
| --- | --- |
| Board under full inference load | measured |
| SSD or other storage | from its datasheet |
| USB devices and modem | from their datasheets |
| Fan | from its datasheet |
| **Total** | sum of the rows |

## Step 2: leave headroom

Choose a supply rated well above the total. A common rule of thumb is to size it so the total sits at roughly 70 to 80 percent of the supply's rating, but treat that as a starting point and follow the vendor's advice when they give a figure. Headroom helps for three reasons:

- Supplies run cooler and last longer when they are not at their limit.
- Efficiency and output quality drop as a supply ages, especially in warm enclosures.
- You will add something to the box later.

Also check the **voltage**, not only the watts. A supply that delivers the right wattage at the wrong voltage will not work, and one that sags below the board's minimum will cause resets.

## Step 3: check the cable

Cables cost voltage. The drop is simply current times resistance:

```text
voltage drop = current x cable resistance (both wires, out and back)
```

A thin or very long DC cable can drop enough voltage to starve a board that draws several amps, even when the supply itself is fine. Symptoms are resets that happen only under load and a voltage reading at the board that is lower than the label on the supply. Measure the voltage at the board's input while the pipeline runs. If it is below the board's minimum, shorten the cable, use a thicker one, or raise the supply voltage where the device accepts a wider range.

## Step 4: if the power comes over Ethernet

Power over Ethernet is convenient for cameras and for small edge boxes, but every PoE standard has a ceiling. The figures below are the power available at the powered device, after cable losses, as published in the IEEE standards. For how PoE compares with Wi-Fi for cameras, see [PoE vs Wi-Fi IP cameras for video analytics](post:poe-vs-wifi-ip-cameras-for-video-analytics).

![Maximum power at the powered device for each PoE standard](img:size-a-power-supply-for-an-edge-ai-device-poe-budget.png)

Two checks matter:

- **The device's class against the standard.** A box that needs more than the standard supplies will boot, then fail when the load rises.
- **The switch's total budget.** A PoE switch has a total power limit across all ports. Several cameras plus an edge box can exceed it even if every port is within its own limit. Add up every powered device and compare with the switch's stated budget.

## Step 5: protect against power loss

Even a well-sized supply cannot stop a site losing power. Decide what should happen when it does:

- A small UPS or battery pack gives the box time to shut down cleanly, which protects the file system and any database. See [Watchdogs for Unattended Edge Boxes](post:watchdogs-for-unattended-edge-boxes) for what should happen when it starts again.
- If you cannot afford a UPS, make the storage tolerant: avoid writing constantly to an SD card, and keep the device's state small and recoverable.

## Step 6: test under full load

Before you leave the site, run a burn-in with the worst-case input and watch for resets:

1. Run the real pipeline at full load for at least a few hours, with every camera connected.
2. Log under-voltage or throttling warnings. Many boards report these in their system logs or through a vendor tool.
3. Check that the temperature has settled, because a hot supply and a hot box often go together. See [Thermal Throttling on Edge Devices](post:thermal-throttling-on-edge-devices).
4. Pull the power once on purpose and confirm the box recovers without a manual step.

## Checklist

- [ ] Peak draw measured with the real pipeline, not guessed
- [ ] Every attached device added to the total
- [ ] Supply rated with clear headroom and the correct voltage
- [ ] Voltage measured at the board's input under load
- [ ] PoE class and total switch budget checked
- [ ] Clean shutdown or recovery plan for power loss
- [ ] Burn-in run with no resets or under-voltage warnings

## Next steps

If the box still misbehaves under load once power is fine, look at heat next: [Thermal Throttling on Edge Devices](post:thermal-throttling-on-edge-devices). When choosing the hardware in the first place, see [Raspberry Pi vs Jetson Orin Nano](post:raspberry-pi-vs-jetson-orin-nano).

Primary reference: [Raspberry Pi documentation: power supply](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#power-supply).
