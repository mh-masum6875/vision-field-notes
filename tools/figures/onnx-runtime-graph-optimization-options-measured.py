"""ONNX Runtime graph optimisation and threading options on YOLO11s (tools/bench/week_suite2.py, results_2026-12-25/graph_opt.json)."""
import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from style import C, INK2, save

d = json.loads((Path(__file__).resolve().parents[1] / "bench" / "results_2026-12-25" / "graph_opt.json").read_text())["results"]
keys = ["disable_all", "basic", "extended", "all_default", "parallel_execution_mode", "spinning_off"]
labels = ["opt off", "basic", "extended", "all\n(default)", "parallel\nmode", "spinning\noff"]
best = np.array([d[k]["best_median_ms"] for k in keys]); worst = np.array([d[k]["worst_median_ms"] for k in keys])
colors = [C[0]] * 4 + [C[1]] * 2
fig, ax = plt.subplots(figsize=(8.4, 4.6))
x = np.arange(len(keys))
ax.bar(x, best, 0.6, color=colors, yerr=[np.zeros(len(keys)), worst - best], error_kw=dict(ecolor="#52514e", capsize=4, lw=1.2))
for xi, b, wv in zip(x, best, worst):
    ax.text(xi, wv + 6, f"{b:.0f}", ha="center", fontsize=10, color=INK2)
ax.set_xticks(x); ax.set_xticklabels(labels)
ax.set_ylim(0, 340)
ax.set_ylabel("Median latency per frame, ms (lower is better)")
ax.set_title("YOLO11s at 640, 6 threads: bar = best repeat, whisker = worst")
save(fig, "onnx-runtime-graph-optimization-options-measured.png")
