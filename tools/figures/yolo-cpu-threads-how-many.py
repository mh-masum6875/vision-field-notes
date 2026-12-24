"""YOLO11s forward-pass latency against CPU thread count, ONNX Runtime and PyTorch (tools/bench/cpu_thread_sweep.py)."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
from style import C, INK2, save

d = json.loads((Path(__file__).resolve().parents[1] / "bench" / "cpu_thread_sweep_result.json").read_text())
th = [1, 2, 3, 4, 6, 8, 12]
fig, ax = plt.subplots(figsize=(8.4, 4.4))
for key, label, color in [("onnxruntime", "ONNX Runtime", C[0]), ("pytorch", "PyTorch", C[1])]:
    best = [d[key][str(t)]["best_median_ms"] for t in th]
    worst = [d[key][str(t)]["worst_median_ms"] for t in th]
    ax.fill_between(th, best, worst, color=color, alpha=0.18, linewidth=0)
    ax.plot(th, best, marker="o", color=color, label=label)
    ax.text(th[-1] + 0.3, best[-1], f"{best[-1]:.0f} ms", color=INK2, va="center", fontsize=10)
ax.axvline(6, color="#8a8984", linestyle=":", linewidth=1.2)
ax.text(6.1, 560, "6 physical cores", color=INK2, fontsize=10)
ax.set_xticks(th)
ax.set_xlim(0.5, 13.3)
ax.set_xlabel("Threads")
ax.set_ylabel("Median latency per frame, ms (lower is better)")
ax.set_title("YOLO11s at 640x640 on a Ryzen 5 4600H, by thread count")
ax.legend(loc="upper right", bbox_to_anchor=(1, 0.9))
save(fig, "yolo-cpu-threads-how-many.png")
