"""Figures for botsort-vs-bytetrack."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from style import C, ACCENT, INK, INK2, save

SLUG = "botsort-vs-bytetrack"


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


fig, ax = canvas(11, 6.4)
ax.text(5.5, 6.05, "BoT-SORT is ByteTrack with two additions", ha="center", fontsize=16, weight="bold", color=ACCENT)
ax.text(2.75, 5.35, "ByteTrack", ha="center", fontsize=15, weight="bold", color=INK)
ax.text(8.25, 5.35, "BoT-SORT", ha="center", fontsize=15, weight="bold", color=INK)
box(ax, 0.6, 4.0, 4.3, 1.0, "Predict", ["Kalman filter moves each track"], C[0])
box(ax, 0.6, 2.7, 4.3, 1.0, "Match high-score boxes", ["first round, by overlap"], C[2])
box(ax, 0.6, 1.4, 4.3, 1.0, "Match low-score boxes", ["second round, recovers weak boxes"], C[2])
box(ax, 6.1, 4.0, 4.3, 1.0, "Predict", ["Kalman filter moves each track"], C[0])
box(ax, 6.1, 2.8, 4.3, 1.0, "+ Camera motion compensation", ["shift predictions if the camera moved"], C[1], fs=11.5)
box(ax, 6.1, 1.6, 4.3, 1.0, "Match in two rounds", ["high-score boxes, then low-score"], C[2])
box(ax, 6.1, 0.4, 4.3, 1.0, "+ Optional ReID", ["does it look like the same object?"], C[6])
ax.text(2.75, 0.75, "cheapest: no pixels examined", ha="center", fontsize=12, color=INK2, style="italic")
ax.text(8.25, 0.02, "each addition costs time per frame", ha="center", fontsize=12, color=INK2, style="italic")
save(fig, f"{SLUG}-what-each-adds.png")
