"""Figures for lightdecision-1-open-weight-decision-model."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from style import C, ACCENT, INK, INK2, GRID, save

SLUG = "lightdecision-1-open-weight-decision-model"


def box(ax, x, y, w, h, text, color, fs=12):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.1",
                                fc=color + "1f", ec=color, lw=1.8))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=INK)


fig, ax = plt.subplots(figsize=(11, 4.6))
ax.set_xlim(0, 11); ax.set_ylim(0, 4.6); ax.axis("off")
ax.text(5.5, 4.25, "One forward pass scores every written option", ha="center",
        fontsize=15, weight="bold", color=ACCENT)
box(ax, 0.3, 2.6, 2.6, 0.9, "Image or video frame", C[0])
box(ax, 0.3, 1.5, 2.6, 0.9, "Question", C[2])
box(ax, 0.3, 0.4, 2.6, 0.9, "List of written options", C[3])
for y in (3.05, 1.95, 0.85):
    ax.annotate("", xy=(3.9, 2.0), xytext=(2.95, y),
                arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1.4, mutation_scale=14))
box(ax, 3.9, 1.35, 2.4, 1.3, "Model\n(one pass)", C[6], fs=13)
ax.annotate("", xy=(7.3, 2.0), xytext=(6.35, 2.0),
            arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1.8, mutation_scale=16))
labels = ["option A", "option B", "option C", "option D"]
probs = [0.55, 0.25, 0.15, 0.05]  # drawing only, not model output
for i, (l, p) in enumerate(zip(labels, probs)):
    y = 3.2 - i * 0.75
    ax.text(7.4, y + 0.2, l, fontsize=11, va="center", color=INK2)
    ax.add_patch(FancyBboxPatch((8.4, y + 0.05), 2.3, 0.3, boxstyle="square,pad=0", fc=GRID, ec="none"))
    ax.add_patch(FancyBboxPatch((8.4, y + 0.05), 2.3 * p, 0.3, boxstyle="square,pad=0", fc=C[1], ec="none"))
ax.text(9.55, 0.15, "one probability per option, adding to 1\n(bars are a drawing, not model output)",
        ha="center", fontsize=9.5, color=INK2, style="italic")
save(fig, f"{SLUG}-one-pass.png")
