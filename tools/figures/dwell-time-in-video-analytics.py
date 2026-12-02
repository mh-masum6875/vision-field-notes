"""Figures for dwell-time-in-video-analytics."""
import matplotlib.pyplot as plt
from style import C, ACCENT, INK2, save

SLUG = "dwell-time-in-video-analytics"
fig, ax = plt.subplots(figsize=(9, 4.6))
# raw: track seen 0-20 s, lost 20-26 s (occluded), seen again 26-50 s
raw = [(0, 20), (26, 50)]
for a, b in raw:
    ax.barh(1, b - a, left=a, color=C[1], height=0.5)
ax.barh(0, 50, left=0, color=C[0], height=0.5)
ax.annotate("track lost for 6 s", xy=(23, 1), xytext=(23, 1.55), ha="center", color=INK2,
            arrowprops=dict(arrowstyle="->", color=INK2))
ax.text(25, 0, "one visit, 50 s (gap shorter than the grace period)", ha="center", va="center", color="white", fontsize=11)
ax.set_yticks([0, 1])
ax.set_yticklabels(["With a grace period", "Raw detections"])
ax.set_xlabel("Time (s)")
ax.set_xlim(0, 52)
ax.set_ylim(-0.5, 1.9)
ax.set_title("A short gap should not split one visit into two", color=ACCENT)
save(fig, f"{SLUG}-grace-period.png")
