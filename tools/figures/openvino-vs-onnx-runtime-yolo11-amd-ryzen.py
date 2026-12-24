"""OpenVINO vs ONNX Runtime on the same ONNX files, 6 threads (tools/bench/week_suite3_openvino.py)."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
from style import C, INK2, save

R = Path(__file__).resolve().parents[1] / "bench" / "results_2027-01-04"
models = json.loads((R / "ov_vs_ort_models.json").read_text())["results"]
sizes = json.loads((R / "ov_vs_ort_sizes.json").read_text())["results"]

fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.6), gridspec_kw={"width_ratios": [1, 1]})
w = 0.38


def panel(ax, keys, labels, data, title, ymax):
    for i, (rt, name, col) in enumerate([("onnxruntime", "ONNX Runtime", C[0]), ("openvino", "OpenVINO", C[1])]):
        x = [k + (i - 0.5) * w for k in range(len(keys))]
        best = [data[k][rt]["best_median_ms"] for k in keys]
        worst = [data[k][rt]["worst_median_ms"] for k in keys]
        ax.bar(x, best, w, color=col, label=name)
        ax.vlines(x, best, worst, color="#0b0b0b", linewidth=1.6)
        ax.hlines(worst, [v - w * 0.2 for v in x], [v + w * 0.2 for v in x], color="#0b0b0b", linewidth=1.6)
        for xi, b, wo in zip(x, best, worst):
            ax.text(xi, wo + ymax * 0.015, f"{b:.0f}", ha="center", va="bottom", fontsize=10, color=INK2)
    ax.set_xticks(range(len(keys)))
    ax.set_xticklabels(labels)
    ax.set_ylim(0, ymax)
    ax.set_title(title, fontsize=12)
    ax.grid(axis="x", visible=False)


panel(a1, ["yolo11n", "yolo11s", "yolo11m"], ["YOLO11n", "YOLO11s", "YOLO11m"], models, "Model size, 640 x 640", 500)
panel(a2, ["320", "480", "640"], ["320", "480", "640"], sizes, "YOLO11s, input size", 190)
a1.set_ylabel("Median latency per frame, ms (lower is better)")
a2.set_xlabel("Input size, pixels")
a1.legend(loc="upper left")
fig.suptitle("OpenVINO vs ONNX Runtime, 6 threads, Ryzen 5 4600H", fontsize=14, fontweight="bold", y=1.02)
fig.text(0.5, -0.03, "Bar = best of three medians; black tick = worst of the three medians", ha="center", color=INK2, fontsize=10)
fig.tight_layout()
save(fig, "openvino-vs-onnx-runtime-yolo11-amd-ryzen.png")
