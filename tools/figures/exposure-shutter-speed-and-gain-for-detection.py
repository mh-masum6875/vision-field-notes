"""Figures for exposure-shutter-speed-and-gain-for-detection."""
import numpy as np
import matplotlib.pyplot as plt
from style import C, ACCENT, INK2, save

SLUG = "exposure-shutter-speed-and-gain-for-detection"
t = np.linspace(1 / 1000, 1 / 15, 300)  # exposure seconds

fig, ax = plt.subplots(figsize=(9, 5))
for speed, col in ((120, C[2]), (480, C[0]), (960, C[1])):
    ax.plot(t * 1000, speed * t, color=col, label=f"{speed} px per second")
ax.set_xlabel("Exposure time (ms)")
ax.set_ylabel("Motion blur (pixels)")
ax.set_title("Blur grows in a straight line with exposure time", color=ACCENT)
ax.legend(title="Object speed in image")
for ms, name in ((4, "1/250 s"), (33.3, "1/30 s")):
    ax.axvline(ms, color=INK2, lw=1, ls="--")
    ax.text(ms + 0.8, ax.get_ylim()[1] * 0.93, name, color=INK2, fontsize=11)
save(fig, f"{SLUG}-blur-vs-exposure.png")
