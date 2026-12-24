"""OpenCV resize cost by interpolation and frame size (tools/bench/week_suite.py, preprocess_cost.json)."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
from style import C, INK2, save

d = json.loads((Path(__file__).resolve().parents[1] / "bench" / "results_2026-12-25" / "preprocess_cost.json").read_text())["results"]
sizes = ["720p", "1080p", "4K"]
methods = [("nearest", "INTER_NEAREST"), ("linear", "INTER_LINEAR"), ("area", "INTER_AREA"), ("cubic", "INTER_CUBIC")]
fig, ax = plt.subplots(figsize=(8.6, 4.6))
w = 0.2
for j, (m, lab) in enumerate(methods):
    vals = [d[f"{s}_resize_to_640x360_{m}"] for s in sizes]
    xs = [i + (j - 1.5) * w for i in range(3)]
    ax.bar(xs, vals, width=w * 0.92, color=C[j], label=lab)
    for xx, v in zip(xs, vals):
        ax.text(xx, v + 0.2, f"{v:.2f}", ha="center", fontsize=8.5, color=INK2)
ax.set_xticks(range(3)); ax.set_xticklabels(["1280x720", "1920x1080", "3840x2160"])
ax.set_xlabel("Source frame size, resized to 640x360")
ax.set_ylabel("Time per resize, ms (lower is better)")
ax.set_ylim(0, 15)
ax.set_title("OpenCV resize cost by interpolation and source size", fontsize=13)
ax.legend(loc="upper left")
save(fig, "yolo-preprocessing-cost-resize-and-decode.png")
