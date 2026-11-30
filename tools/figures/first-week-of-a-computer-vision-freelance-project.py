"""Figures for first-week-of-a-computer-vision-freelance-project."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from style import C, ACCENT, INK, INK2, save

SLUG = "first-week-of-a-computer-vision-freelance-project"

days = [
    ("Day 1", "Get real\nfootage", C[0]),
    ("Day 2", "Write the\ntarget down", C[2]),
    ("Day 3", "Set aside a\ntest set", C[3]),
    ("Day 4", "Run a plain\nbaseline", C[1]),
    ("Day 5", "Report back,\nsurprises first", C[6]),
]
fig, ax = plt.subplots(figsize=(11, 3.6))
ax.set_xlim(0, 11); ax.set_ylim(0, 3.6); ax.axis("off")
ax.text(5.5, 3.25, "Week one: find the surprises while they are cheap", ha="center",
        fontsize=15, weight="bold", color=ACCENT)
w, gap = 1.8, 0.35
for i, (d, t, col) in enumerate(days):
    x = 0.2 + i * (w + gap)
    ax.add_patch(FancyBboxPatch((x, 0.6), w, 1.9, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=col + "1f", ec=col, lw=1.8))
    ax.text(x + w / 2, 2.1, d, ha="center", va="center", fontsize=13, weight="bold", color=INK)
    ax.text(x + w / 2, 1.3, t, ha="center", va="center", fontsize=11.5, color=INK2)
    if i < len(days) - 1:
        ax.annotate("", xy=(x + w + gap - 0.03, 1.55), xytext=(x + w + 0.03, 1.55),
                    arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1.6, mutation_scale=16))
save(fig, f"{SLUG}-five-days.png")
