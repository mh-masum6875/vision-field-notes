"""Figure for find-label-errors-with-model-disagreements."""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from style import C, ACCENT, INK2, CRIT, save

SLUG = "find-label-errors-with-model-disagreements"
fig, axes = plt.subplots(1, 3, figsize=(11, 3.8))
panels = [
    ("Missing label", [], [(2, 2, 7, 8, "car", 0.93)]),
    ("Wrong class", [(2, 2, 8, 8, "truck")], [(2.2, 2.1, 8, 7.9, "car", 0.91)]),
    ("Phantom or loose box", [(1, 1, 9, 9, "person")], []),
]
for ax, (title, gt, pred) in zip(axes, panels):
    ax.set_xlim(0, 10); ax.set_ylim(10, 0)
    ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(True)
    for x1, y1, x2, y2, name in gt:
        ax.add_patch(Rectangle((x1, y1), x2 - x1, y2 - y1, fill=False, ec=C[0], lw=2.5))
        ax.text(x1, y1 - 0.2, f"label: {name}", color=C[0], fontsize=10)
    for x1, y1, x2, y2, name, conf in pred:
        ax.add_patch(Rectangle((x1, y1), x2 - x1, y2 - y1, fill=False, ec=C[1], lw=2.5, ls="--"))
        ax.text(x1, y2 + 0.8, f"model: {name} {conf:.2f}", color=C[1], fontsize=10)
    ax.set_title(title, fontsize=12, color=ACCENT)
fig.suptitle("Solid = human label, dashed = model prediction", color=INK2, fontsize=11, y=0.02)
save(fig, f"{SLUG}-types.png")
