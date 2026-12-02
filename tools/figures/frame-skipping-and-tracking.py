"""Figure for frame-skipping-and-tracking. Pure geometry, no model involved."""
import numpy as np
import matplotlib.pyplot as plt
from style import C, ACCENT, save

SLUG = "frame-skipping-and-tracking"


def iou_shift(w, h, dx):
    """IoU of a w x h box with the same box moved dx pixels sideways."""
    inter = max(w - abs(dx), 0) * h
    return inter / (2 * w * h - inter)


stride = np.arange(1, 11)
fig, ax = plt.subplots(figsize=(8.5, 4.6))
for i, (label, w, v) in enumerate([("person 60 px wide, 4 px/frame", 60, 4),
                                   ("person 60 px wide, 10 px/frame", 60, 10),
                                   ("car 160 px wide, 10 px/frame", 160, 10)]):
    ax.plot(stride, [iou_shift(w, 2 * w, v * s) for s in stride], marker="o", color=C[i], label=label)
ax.set_xlabel("Stride (process every Nth frame)")
ax.set_ylabel("IoU of the same object, consecutive processed frames")
ax.set_ylim(0, 1.02)
ax.set_title("Overlap between processed frames falls as the stride grows", color=ACCENT)
ax.legend()
save(fig, f"{SLUG}-iou.png")
