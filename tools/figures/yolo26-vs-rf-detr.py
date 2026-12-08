"""Accuracy against latency, from the Roboflow table quoted in the post."""
from style import plt, C, INK2, save

yolo = {"n": (1.7, 40.3), "s": (2.6, 47.7), "m": (4.4, 52.5), "l": (5.7, 54.1), "x": (9.6, 56.9)}
rfdetr = {"Nano": (2.3, 48.4), "Small": (3.5, 53.0), "Medium": (4.4, 54.7), "Large": (6.8, 56.5)}

fig, ax = plt.subplots(figsize=(8, 4.8))
for name, data, color, prefix, dy in (("YOLO26", yolo, C[0], "", -15), ("RF-DETR", rfdetr, C[1], "", 9)):
    xs, ys = zip(*data.values())
    ax.plot(xs, ys, "o-", color=color, label=name, markersize=7)
    for k, (x, y) in data.items():
        ax.annotate(prefix + k, (x, y), textcoords="offset points", xytext=(0, dy), ha="center",
                    fontsize=10, color=color)
ax.set_ylim(37, 61)
ax.set_xlabel("Latency (ms), as published by Roboflow")
ax.set_ylabel("COCO AP50:95")
ax.set_title("Published accuracy against latency", loc="left")
ax.legend(loc="lower right")
fig.text(0.01, -0.02, "Vendor benchmark figures, not measured by me. Up and to the left is better.",
         fontsize=9, color=INK2)
save(fig, "yolo26-vs-rf-detr-accuracy-latency.png")
