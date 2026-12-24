"""YOLO11s FP32 against dynamically quantized INT8 in ONNX Runtime: latency and file size (tools/bench/week_suite.py, int8_dynamic.json)."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
from style import C, INK2, save

d = json.loads((Path(__file__).resolve().parents[1] / "bench" / "results_2026-12-25" / "int8_dynamic.json").read_text())["results"]
keys = [("fp32", "FP32 model"), ("int8_dynamic", "INT8 (dynamic quantization)")]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.2, 4.4), gridspec_kw={"width_ratios": [1.5, 1]})
for i, (k, lab) in enumerate(keys):
    b, w = d[k]["best_median_ms"], d[k]["worst_median_ms"]
    a1.bar(i, b, color=C[i], width=0.55)
    a1.plot([i, i], [b, w], color=INK2, linewidth=1.5)
    a1.plot([i - 0.08, i + 0.08], [w, w], color=INK2, linewidth=1.5)
    a1.text(i + 0.33, b, f"{b:.0f} ms", va="center", fontsize=11)
a1.set_xticks([0, 1]); a1.set_xticklabels([k[1] for k in keys], fontsize=10)
a1.set_xlim(-0.6, 1.9); a1.set_ylim(0, 1850)
a1.set_ylabel("Median latency per frame, ms (lower is better)")
a1.set_title("Latency", fontsize=12)
for i, (k, lab) in enumerate(keys):
    s = d[k]["file_mb"]
    a2.bar(i, s, color=C[i], width=0.55)
    a2.text(i, s + 0.8, f"{s} MB", ha="center", fontsize=11)
a2.set_xticks([0, 1]); a2.set_xticklabels(["FP32", "INT8"])
a2.set_ylim(0, 42); a2.set_ylabel("File size, MB"); a2.set_title("File size", fontsize=12)
fig.suptitle("YOLO11s in ONNX Runtime, 6 threads, Ryzen 5 4600H", fontsize=13, fontweight="bold", y=1.02)
save(fig, "yolo-int8-dynamic-quantization-slower-on-cpu.png")
