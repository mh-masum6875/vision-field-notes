"""Official Ultralytics figures quoted in the post."""
from style import plt, C, INK2, save

fig, (a, b) = plt.subplots(1, 2, figsize=(8, 4), gridspec_kw={"width_ratios": [3, 2]})
for off, vals, color, name in ((-0.2, (39.5, 54.7), C[0], "YOLO11"), (0.2, (40.9, 57.5), C[1], "YOLO26")):
    bars = a.bar([i + off for i in range(2)], vals, 0.38, color=color, label=name)
    a.bar_label(bars, fmt="%.1f", fontsize=10)
a.set_xticks(range(2), ["Nano", "Extra large"])
a.set_ylim(0, 68)
a.set_title("COCO mAP50-95", loc="left", fontsize=12)
a.legend(loc="upper left")
a.grid(axis="x", visible=False)

bars = b.bar(["YOLO11n", "YOLO26n"], (56.1, 38.9), 0.55, color=[C[0], C[1]])
b.bar_label(bars, fmt="%.1f ms", fontsize=10)
b.set_ylim(0, 68)
b.set_title("CPU ONNX time per image", loc="left", fontsize=12)
b.grid(axis="x", visible=False)

fig.tight_layout()
fig.text(0.01, -0.03, "Ultralytics documentation figures at 640 px, not measured by me.", fontsize=9, color=INK2)
save(fig, "yolo11-vs-yolo26-figures.png")
