"""Postprocess time (NMS included) against confidence threshold, YOLO11s PyTorch CPU (tools/bench/week_suite.py, nms_cost.json)."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
from style import C, INK2, save

d = json.loads((Path(__file__).resolve().parents[1] / "bench" / "results_2026-12-25" / "nms_cost.json").read_text())["results"]
confs = ["0.5", "0.25", "0.1", "0.01", "0.001"]
post = [d[c]["postprocess_ms_median"] for c in confs]
mx = [d[c]["postprocess_ms_max"] for c in confs]
inf = [d[c]["inference_ms_median"] for c in confs]
box = [d[c]["boxes_median"] for c in confs]
fig, ax = plt.subplots(figsize=(8.4, 4.6))
x = range(len(confs))
ax.bar(x, post, color=C[0], width=0.55, label="Postprocess median (includes NMS)")
ax.scatter(x, mx, color=C[1], zorder=3, s=40, label="Slowest of 40 runs")
for i in x:
    ax.text(i, post[i] + 0.12, f"{post[i]:.2f} ms", ha="center", fontsize=10, color=INK2)
ax.set_xticks(list(x))
ax.set_xticklabels([f"conf {c}\n{box[i]} boxes\ninference {inf[i]:.0f} ms" for i, c in enumerate(confs)], fontsize=10)
ax.set_ylim(0, 8.2)
ax.set_ylabel("Postprocess time per frame, ms")
ax.set_title("Postprocess time stays small as the threshold drops", fontsize=13)
ax.legend(loc="upper right")
save(fig, "yolo-confidence-threshold-nms-cost.png")
