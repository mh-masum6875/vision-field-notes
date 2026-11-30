"""Figures for how-many-pixels-on-target-camera-distance-and-lens."""
import math
import numpy as np
import matplotlib.pyplot as plt
from style import C, ACCENT, INK2, save

SLUG = "how-many-pixels-on-target-camera-distance-and-lens"
W, OBJ = 1920, 0.5
d = np.linspace(5, 40, 200)


def px(hfov, dist):
    f = (W / 2) / math.tan(math.radians(hfov) / 2)
    return f * OBJ / dist


fig, ax = plt.subplots(figsize=(9, 5))
for hfov, col in ((90, C[1]), (60, C[0])):
    ax.plot(d, px(hfov, d), color=col, label=f"{hfov}° lens")
for hfov, col in ((90, C[1]), (60, C[0])):
    ax.scatter([20], [px(hfov, 20)], color=col, zorder=5)
    ax.annotate(f"{px(hfov, 20):.0f} px at 20 m", (20, px(hfov, 20)), textcoords="offset points",
                xytext=(12, 8) if hfov == 60 else (12, -20), fontsize=11, color=INK2)
ax.set_xlabel("Distance from camera (m)")
ax.set_ylabel("Width of a 0.5 m object (pixels)")
ax.set_title("Pixels on target, 1920 px wide image", color=ACCENT)
ax.legend()
save(fig, f"{SLUG}-width-vs-distance.png")
