"""YOLO11s ONNX Runtime per-image time by batch size on CPU (tools/bench/week_suite.py)."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
from style import C, INK, INK2, save

d = json.loads((Path(__file__).resolve().parents[1] / "bench" / "results_2026-12-25" / "batch_sizes.json").read_text())["results"]
bs = [1, 2, 4, 8, 16]
per = [d[str(b)]["per_image_ms_best"] for b in bs]
per_worst = [d[str(b)]["worst_median_ms"] / b for b in bs]
ips = [d[str(b)]["images_per_s"] for b in bs]

fig, ax = plt.subplots(figsize=(8.4, 4.4))
x = range(len(bs))
ax.bar(x, per, color=C[0], width=0.6)
ax.errorbar(x, per, yerr=[[0] * len(bs), [w - p for w, p in zip(per_worst, per)]], fmt="none", ecolor=INK2, capsize=4, linewidth=1.2)
for i in x:
    ax.text(i, per_worst[i] + 4, f"{per[i]:.0f} ms\n{ips[i]} img/s", color=INK, fontsize=10, ha="center", va="bottom")
ax.set_xticks(list(x))
ax.set_xticklabels([str(b) for b in bs])
ax.set_ylim(0, 215)
ax.set_xlabel("Batch size (images per forward pass)")
ax.set_ylabel("Time per image, ms (lower is better)")
ax.set_title("YOLO11s at 640 on a Ryzen 5 4600H, by batch size")
ax.grid(axis="x", visible=False)
save(fig, "yolo-batch-size-cpu-throughput.png")
