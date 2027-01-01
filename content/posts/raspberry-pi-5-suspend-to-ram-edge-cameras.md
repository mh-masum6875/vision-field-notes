---
title: "Raspberry Pi 5 Suspend to RAM: Setup, Power Draw and Limits"
description: "Raspberry Pi 5 now has a preview of suspend to RAM. How to enable it, what it draws, how to wake it, and what it means for camera projects."
category: "Edge Hardware and Deployment"
date: 2026-12-08
updated: 2026-12-12
tags: [raspberry-pi, edge-ai, power, deployment, low-power]
retired: true
---

The Raspberry Pi 5 can now sleep. On 7 December 2026, Raspberry Pi [announced a preview of suspend to RAM](https://www.raspberrypi.com/news/suspend-to-ram-comes-to-raspberry-pi-5/) for the Pi 5, Compute Module 5, Pi 500 and Pi 500+. The company reports 230 to 370 mW on a Pi 5 while suspended. The board keeps your programs in memory and carries on where it stopped when it wakes. It is opt-in, it needs beta software, and the Pi cannot run your detector while it is asleep.

*Last checked 12 December 2026.*

**Update, 12 December 2026:** Raspberry Pi has published [its own power measurements](https://www.raspberrypi.com/news/reducing-raspberry-pis-carbon-footprint-with-the-right-low-power-modes/) for sleep, halt and idle on the Pi 5. Sleep came out at 0.35 W. A full halt with one bootloader setting changed drew even less, 0.12 W, but the board then has to boot from scratch. I added a section on [choosing between sleep and halt](#sleep-or-halt) below.

## How to enable it

You need the current 64-bit Raspberry Pi OS (Trixie). According to the announcement, SD card, eMMC and NVMe boot are fine, but USB boot and network boot are not recommended yet.

1. Rewrite the bootloader. In Raspberry Pi Imager, write the bootloader recovery image to a spare SD card and boot from it once. The announcement says a normal A/B bootloader update is not enough.
2. Run `sudo raspi-config`, open Advanced Options, then Beta access, and enable beta software.
3. Update the system:

```bash
sudo apt update
sudo apt full-upgrade
```

4. Suspend from the shutdown menu on the desktop, or from a terminal:

```bash
systemctl suspend
```

Step 2 pulls in a pre-release kernel. I would not do this on a box that a customer depends on. Try it on a spare card first.

## How much power it saves

Raspberry Pi gives two figures: 230 to 370 mW at the board, and under 600 mW (typically 450 mW) measured at the wall with the official USB-C supply.

[Jeff Geerling's write-up](https://www.jeffgeerling.com/blog/2026/pi-5-suspend-to-ram/) reports about 150 mW suspended, about 2.3 W idle on the desktop and about 1.3 W shut down with default settings, using a USB-C power analyser. He notes that engineers saw some chips draw more than others, so your board may differ.

Here is rough arithmetic, not a measurement. Twelve hours at 2.3 W is about 28 Wh. Twelve hours at 0.37 W, the top of the official range, is under 5 Wh. A Pi running inference draws more than an idle one, so measure your own setup before you size a battery. My guide to [sizing an edge AI power supply](post:size-a-power-supply-for-an-edge-ai-device) explains how.

Remember that cameras, switches and other hardware with their own supply keep drawing power while the Pi sleeps.

<h2 id="sleep-or-halt">Sleep or halt: which one to use</h2>

On 11 December, Raspberry Pi published these figures for a Pi 5. They are averages from one board of each model, for the Pi alone, and sleep was measured with the preview software.

| State | Power | When it wakes |
|---|---|---|
| Idle, display attached, no keyboard or mouse | 2.5 W | Already running |
| Halted, factory default | 1.39 W | Full boot |
| Sleep (suspend to RAM) | 0.35 W | Resumes in a few seconds |
| Halted with `POWER_OFF_ON_HALT=1` | 0.12 W | Full boot |

The surprise is the second row. A Pi 5 that you have shut down still draws more than half its idle power unless you change the bootloader setting. If your project already halts between jobs, fix that first. It does not need the beta software.

Open the bootloader configuration:

```bash
sudo rpi-eeprom-config --edit
```

Then set these two lines, which the [Raspberry Pi RTC documentation](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#real-time-clock-rtc) gives for timed wake-ups:

```ini
POWER_OFF_ON_HALT=1
WAKE_ON_GPIO=0
```

To halt now and start again in ten minutes:

```bash
echo +600 | sudo tee /sys/class/rtc/rtc0/wakealarm
sudo halt
```

How I would choose:

- **A capture every few hours or once a day:** halt with the setting above. A full boot hardly matters, and you stay on production software.
- **A capture every few minutes, or a user waiting at a screen:** sleep. Booting, loading Python and loading a model each time costs time and energy, and that can cancel the lower halt figure.
- **In between:** measure both. The gap between 0.35 W and 0.12 W is only about 5.5 Wh over a full day.

Two cautions. The [bootloader documentation](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#POWER_OFF_ON_HALT) warns that this setting can cause problems with some HATs, because the 5 V supply stays on while the other outputs are off. Test it with your accelerator or camera HAT attached. After a halt your program also starts from nothing, so it must start on boot and read its state from disk.

Raspberry Pi says a full white paper with more products is coming, but gives no date.

## What can wake it

- **Power button.** The basic method.
- **Real-time clock alarm.** The Pi can wake at a set time. This is the useful one for unattended devices.
- **HDMI CEC or hot plug.** Optional.

A timed wake looks like this, using the commands from the official camera example. The first line clears any old alarm, the second sets one 60 seconds ahead:

```bash
echo 0 | sudo tee /sys/class/rtc/rtc0/wakealarm
echo +60 | sudo tee /sys/class/rtc/rtc0/wakealarm
sudo systemctl suspend
```

What does not work yet matters more for some projects. A Raspberry Pi engineer said in the comments that the power button is currently the only GPIO wake signal, and that waking from other pins might come later. So do not plan on wiring a motion sensor to any pin and having it wake the board. Geerling also reports that USB devices cannot wake it and that Wake-on-LAN does not work.

## What this means for camera and vision projects

**Good fit: scheduled capture.** Time-lapse, a plant or tank check every few minutes, or counting only during opening hours. Wake on the clock, take a frame, run the model, save the result and sleep again. The official example does the capture part with picamera2.

**Poor fit: always-on monitoring.** If you must catch an event whenever it happens, a sleeping Pi will miss it. For that, lower the frame rate or process only part of the image instead. See [cropping to a region of interest before inference](post:crop-to-roi-before-inference).

**Test your reconnects.** I would expect network streams to be broken after a long sleep, because the camera on the other end keeps running and will drop the session. Make sure your code notices a dead stream and opens it again. The patterns in [handling RTSP dropouts](post:handling-rtsp-dropouts-and-reconnects) apply directly.

**Check your monitoring.** A heartbeat alert will fire every night if it does not know the device sleeps on purpose. Teach it the schedule, and read [watchdogs for unattended edge boxes](post:watchdogs-for-unattended-edge-boxes) before you combine sleep with automatic reboots.

**Plan for power loss.** A Raspberry Pi engineer said the system syncs to disk before suspending, so the file system should survive a power cut during sleep, but unsaved data in your program is lost. Write results to disk before you suspend.

## What is still unclear

- **AI HAT and Hailo accelerators.** The announcement does not say whether they resume cleanly. Run a long loop of suspend and wake on your own hardware and check that inference still works after each one.
- **USB cameras and storage.** Test that each device comes back with the same name and settings.
- **Resume time on your setup.** Geerling reports under a second on his Pi 5. Your application may take longer to be ready, for example while it reconnects a camera.
- **Release date.** An engineer said the pre-release kernel should reach a production kernel "before too long". No date was given.
- **Older boards.** The preview does not cover the Pi 4 or earlier, and staff comments suggest the same method will not work there.

## What to do now

If your device only needs to work at set times, try the preview on a spare card and measure power with your real camera attached. If it is already deployed, wait for the production release. For the rest of the reliability basics, see [power, cooling and storage for an edge AI box](post:power-cooling-storage-edge-ai-box).
