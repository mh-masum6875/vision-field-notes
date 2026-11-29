"""Figures for improve-computer-vision-skills."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from style import C, ACCENT, INK, INK2, save

SLUG = "improve-computer-vision-skills"


def box(ax, x, y, w, h, title, lines, color, fs=13):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=color + "1f", ec=color, lw=1.8))
    ax.text(x + w / 2, y + h - 0.32, title, ha="center", va="center", fontsize=fs + 1, weight="bold", color=INK)
    for i, line in enumerate(lines):
        ax.text(x + w / 2, y + h - 0.75 - i * 0.36, line, ha="center", va="center", fontsize=fs - 1.5, color=INK2)


def arrow(ax, p, q):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1.8, mutation_scale=18))


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    return fig, ax


fig, ax = canvas(11, 5.6)
ax.text(5.5, 5.25, "Skill comes from going round the loop, not from watching it",
        ha="center", fontsize=15.5, weight="bold", color=ACCENT)
box(ax, 0.7, 3.0, 3.0, 1.4, "1. Train", ["a baseline on", "your own data"], C[0])
box(ax, 7.3, 3.0, 3.0, 1.4, "2. Look at failures", ["open the images,", "not the score"], C[1])
box(ax, 7.3, 0.6, 3.0, 1.4, "3. Group by cause", ["two or three causes", "explain most errors"], C[2])
box(ax, 0.7, 0.6, 3.0, 1.4, "4. Fix data or setup", ["labels, coverage,", "thresholds"], C[6])
arrow(ax, (3.85, 3.7), (7.15, 3.7))
arrow(ax, (8.8, 2.9), (8.8, 2.1))
arrow(ax, (7.15, 1.3), (3.85, 1.3))
arrow(ax, (2.2, 2.1), (2.2, 2.9))
ax.text(5.5, 2.5, "most of the gain is in steps 3 and 4", ha="center", fontsize=12.5, color=INK2, style="italic")
save(fig, f"{SLUG}-loop.png")
