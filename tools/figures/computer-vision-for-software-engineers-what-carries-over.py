"""Figures for computer-vision-for-software-engineers-what-carries-over."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from style import C, ACCENT, INK, INK2, save

SLUG = "computer-vision-for-software-engineers-what-carries-over"

left = ["Version control", "Testing", "Profiling", "Deployment", "Monitoring"]
right = ["Scores are not facts", "Data is part of the program", "Failure depends on conditions",
         "Pre-processing must match", "The world drifts"]

fig, ax = plt.subplots(figsize=(11, 5.4))
ax.set_xlim(0, 11); ax.set_ylim(0, 5.4); ax.axis("off")
ax.text(5.5, 5.05, "Mostly engineering you already know", ha="center", fontsize=15, weight="bold", color=ACCENT)
ax.text(2.75, 4.5, "Carries over", ha="center", fontsize=14, weight="bold", color=INK)
ax.text(8.25, 4.5, "Genuinely new", ha="center", fontsize=14, weight="bold", color=INK)
for col, items, x, c in ((0, left, 0.5, C[2]), (1, right, 5.75, C[1])):
    for i, label in enumerate(items):
        y = 3.55 - i * 0.78
        ax.add_patch(FancyBboxPatch((x, y), 4.5, 0.6, boxstyle="round,pad=0.02,rounding_size=0.1",
                                    fc=c + "1f", ec=c, lw=1.6))
        ax.text(x + 2.25, y + 0.3, label, ha="center", va="center", fontsize=12.5, color=INK2)
save(fig, f"{SLUG}-two-columns.png")
