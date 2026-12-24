"""PyTorch against ONNX Runtime, YOLO11 n/s/m, 640, 6 threads (tools/bench/week_suite2.py, torch_vs_ort.json)."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
from style import C, INK2, save

d = json.loads((Path(__file__).resolve().parents[1] / "bench" / "results_2026-12-25" / "torch_vs_ort.json").read_text())["results"]
names = ["yolo11n", "yolo11s", "yolo11m"]
fig, ax = plt.subplots(figsize=(8.4, 4.4))
w = 0.34
for j, (key, label, col) in enumerate([("pytorch", "PyTorch", C[1]), ("onnxruntime", "ONNX Runtime", C[0])]):
    best = [d[n][key]["best_median_ms"] for n in names]
    worst = [d[n][key]["worst_median_ms"] for n in names]
    xs = [i + (j - 0.5) * w for i in range(3)]
    ax.bar(xs, best, width=w, color=col, label=label)
    ax.errorbar(xs, best, yerr=[[0] * 3, [a - b for a, b in zip(worst, best)]], fmt="none", ecolor=INK2, capsize=4, linewidth=1.4)
    for xx, b, wv in zip(xs, best, worst):
        ax.text(xx, wv + 10, f"{b:.0f}", ha="center", fontsize=11, color=INK2)
ax.set_xticks(range(3))
ax.set_xticklabels(["11n", "11s", "11m"])
ax.set_ylim(0, 820)
ax.set_xlabel("Model (bar = best repeat, whisker = worst repeat)")
ax.set_ylabel("Median latency, ms (lower is better)")
ax.set_title("PyTorch vs ONNX Runtime, 640, 6 threads")
ax.legend(loc="upper left")
ax.grid(axis="x", visible=False)
save(fig, "pytorch-vs-onnx-runtime-yolo11-n-s-m.png")
