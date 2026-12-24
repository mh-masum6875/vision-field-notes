"""YOLO11s latency against thread count, OpenVINO (this session) and ONNX Runtime (earlier post)."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
from style import C, INK2, MUTED, save

d = json.loads((Path(__file__).resolve().parents[1] / "bench" / "results_2027-01-04" / "ov_threads.json").read_text())["results"]
th = [1, 2, 3, 4, 6, 8, 12]
ort = [367, 189, 168, 138, 117, 103, 99]  # from yolo-cpu-threads-how-many, measured in a different session
best = [d[str(t)]["best_median_ms"] for t in th]
worst = [d[str(t)]["worst_median_ms"] for t in th]
fig, ax = plt.subplots(figsize=(8.4, 4.6))
ax.fill_between(th, best, worst, color=C[1], alpha=0.18, linewidth=0)
ax.plot(th, best, marker="o", color=C[1], label="OpenVINO (this test)")
ax.plot(th, ort, marker="s", color=C[0], linestyle="--", label="ONNX Runtime (earlier post, different session)")
ax.text(12.3, best[-1] + 6, f"{best[-1]:.0f} ms", color=INK2, va="center", fontsize=10)
ax.text(12.3, ort[-1] - 6, f"{ort[-1]:.0f} ms", color=INK2, va="center", fontsize=10)
ax.axvline(6, color=MUTED, linestyle=":", linewidth=1.2)
ax.text(6.1, 395, "6 physical cores", color=INK2, fontsize=10)
ax.set_xticks(th)
ax.set_xlim(0.5, 13.4)
ax.set_ylim(0, 450)
ax.set_xlabel("Threads")
ax.set_ylabel("Median latency per frame, ms (lower is better)")
ax.set_title("YOLO11s at 640x640, latency by thread count")
ax.legend(loc="lower left", frameon=True, facecolor="white", edgecolor="white", framealpha=1)
save(fig, "openvino-thread-count-yolo11s.png")
