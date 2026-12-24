"""Sequential against threaded capture, three repeats each (tools/bench/week_suite.py, results_2026-12-25/threaded_pipeline.json)."""
import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from style import C, INK2, save

d = json.loads((Path(__file__).resolve().parents[1] / "bench" / "results_2026-12-25" / "threaded_pipeline.json").read_text())["results"]
series = [("Sequential", d["sequential_fps"], C[0]), ("Capture thread", d["threaded_decode_fps"], C[1])]
fig, ax = plt.subplots(figsize=(8.4, 4.2))
for i, (name, v, color) in enumerate(series):
    jit = np.array([-0.06, 0, 0.06])
    ax.scatter(np.full(3, i) + jit, v, s=70, color=color, zorder=3)
    ax.hlines(np.mean(v), i + 0.12, i + 0.28, color=color, linewidth=2)
    ax.text(i + 0.31, np.mean(v), f"mean {np.mean(v):.1f}", va="center", fontsize=10, color=INK2)
    for xi, yi in zip(np.full(3, i) + jit, v):
        ax.text(xi - 0.05, yi, f"{yi}", ha="right", va="center", fontsize=9, color=INK2)
ax.set_xticks([0, 1]); ax.set_xticklabels([s[0] for s in series])
ax.set_xlim(-0.6, 1.8); ax.set_ylim(8, 11)
ax.set_ylabel("Frames per second (higher is better)")
ax.set_title("YOLO11s at 480, 1080p clip: three repeats each")
save(fig, "yolo-threaded-capture-pipeline-measured.png")
