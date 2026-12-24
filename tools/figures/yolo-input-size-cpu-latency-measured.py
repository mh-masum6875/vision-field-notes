"""YOLO11s ONNX Runtime latency by input size, with the pixel-count prediction (tools/bench/week_suite.py)."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
from style import C, INK, INK2, save

d = json.loads((Path(__file__).resolve().parents[1] / "bench" / "results_2026-12-25" / "input_sizes.json").read_text())["results"]
sizes = [320, 416, 480, 640, 800, 960, 1280]
best = [d[str(s)]["best_median_ms"] for s in sizes]
worst = [d[str(s)]["worst_median_ms"] for s in sizes]
base = d["640"]["best_median_ms"]
pred = [base * (s / 640) ** 2 for s in sizes]

fig, ax = plt.subplots(figsize=(8.4, 4.6))
x = range(len(sizes))
ax.bar(x, best, color=C[0], width=0.6, label="Measured median (best of 3)")
ax.errorbar(x, best, yerr=[[0] * len(sizes), [w - b for w, b in zip(worst, best)]], fmt="none", ecolor=INK2, capsize=4, linewidth=1.2)
ax.plot(x, pred, linestyle="none", marker="D", color=C[1], markersize=7, label="Pixel-count prediction from 640")
for i, b in enumerate(best):
    ax.text(i, max(b, worst[i], pred[i]) + 12, f"{b:.0f} ms", color=INK, fontsize=10, ha="center")
ax.set_xticks(list(x))
ax.set_xticklabels([str(s) for s in sizes])
ax.set_ylim(0, 760)
ax.set_xlabel("Input size (square, pixels)")
ax.set_ylabel("Median latency per frame, ms (lower is better)")
ax.set_title("YOLO11s ONNX Runtime by input size, Ryzen 5 4600H")
ax.legend(loc="upper left")
ax.grid(axis="x", visible=False)
save(fig, "yolo-input-size-cpu-latency-measured.png")
