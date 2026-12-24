"""Cold start and resident memory of YOLO11 ONNX models in fresh processes (tools/bench/week_suite2.py, cold_start.json)."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
from style import C, INK2, save

d = json.loads((Path(__file__).resolve().parents[1] / "bench" / "results_2026-12-25" / "cold_start.json").read_text())["results"]
names = ["yolo11n", "yolo11s", "yolo11m", "yolo11l"]
lab = ["11n", "11s", "11m", "11l"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.4), gridspec_kw={"width_ratios": [1.7, 1]})
w = 0.26
for j, (key, label, col) in enumerate([("session_create_ms", "Create session", C[0]), ("first_run_ms", "First run", C[1]), ("second_run_ms", "Second run", C[2])]):
    means = [sum(d[n][key]) / 3 for n in names]
    xs = [i + (j - 1) * w for i in range(4)]
    a1.bar(xs, means, width=w, color=col, label=label)
    for xx, n in zip(xs, names):
        a1.scatter([xx] * 3, d[n][key], color="#0b0b0b", s=9, zorder=3)
a1.set_xticks(range(4))
a1.set_xticklabels(lab)
a1.set_ylabel("Time, ms (bar = mean, dots = repeats)")
a1.set_title("Time to first result")
a1.legend(loc="upper left")
a1.grid(axis="x", visible=False)
rss = [sum(d[n]["rss_after_mb"]) / 3 for n in names]
a2.bar(range(4), rss, color=C[3], width=0.6)
a2.axhline(60, color="#8a8984", linestyle=":", linewidth=1.2)
for i, v in enumerate(rss):
    a2.text(i, v + 8, f"{v:.0f}", ha="center", fontsize=11, color=INK2)
a2.set_xticks(range(4))
a2.set_xticklabels(lab)
a2.set_ylim(0, 500)
a2.set_ylabel("Resident MB (dotted: 60 before load)", fontsize=10)
a2.set_title("Memory")
a2.grid(axis="x", visible=False)
fig.suptitle("YOLO11 in ONNX Runtime, fresh process, Ryzen 5 4600H", fontweight="bold", fontsize=14, y=1.02)
save(fig, "yolo-cold-start-and-memory-onnx-runtime.png")
