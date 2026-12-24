"""YOLO11 n/s/m/l ONNX Runtime latency at 640 on 6 threads (tools/bench/week_suite.py, results_2026-12-25/model_sizes.json)."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
from style import C, INK2, save

d = json.loads((Path(__file__).resolve().parents[1] / "bench" / "results_2026-12-25" / "model_sizes.json").read_text())["results"]
names = ["yolo11n", "yolo11s", "yolo11m", "yolo11l"]
best = [d[n]["best_median_ms"] for n in names]
worst = [d[n]["worst_median_ms"] for n in names]
fig, ax = plt.subplots(figsize=(8.4, 4.4))
x = range(4)
ax.bar(x, best, color=C[0], width=0.6)
ax.errorbar(x, best, yerr=[[0] * 4, [w - b for w, b in zip(worst, best)]], fmt="none", ecolor=INK2, capsize=5, linewidth=1.5)
for i, (b, w) in enumerate(zip(best, worst)):
    ax.text(i, w + 12, f"{b:.0f} ms\n{b / best[0]:.1f}x", ha="center", va="bottom", fontsize=11, color=INK2)
ax.set_xticks(list(x))
ax.set_xticklabels(["11n", "11s", "11m", "11l"])
ax.set_ylim(0, 640)
ax.set_xlabel("Model")
ax.set_ylabel("Median latency, ms (lower is better)")
ax.set_title("YOLO11 forward pass at 640, ONNX Runtime, 6 threads")
ax.grid(axis="x", visible=False)
save(fig, "yolo11-n-s-m-l-cpu-latency-measured.png")
