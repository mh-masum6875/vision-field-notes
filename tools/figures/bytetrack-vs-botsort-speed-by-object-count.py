"""Tracker update() time against number of simulated objects (tools/bench/week_suite3_trackers.py)."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
from style import C, INK2, save

d = json.loads((Path(__file__).resolve().parents[1] / "bench" / "results_2027-01-04" / "trackers.json").read_text())["results"]
n = [5, 20, 50, 100, 200]
series = [("bytetrack", "ByteTrack", C[0], "o"),
          ("botsort_gmc_none", "BoT-SORT, gmc_method none", C[2], "s"),
          ("botsort_gmc_sparseOptFlow_default", "BoT-SORT, default (sparseOptFlow)", C[1], "^")]
fig, ax = plt.subplots(figsize=(8.4, 4.6))
for key, label, color, mk in series:
    med = [d[key][str(k)]["median_ms"] for k in n]
    worst = [d[key][str(k)]["median_ms_worst_repeat"] for k in n]
    ax.fill_between(n, med, worst, color=color, alpha=0.15, linewidth=0)
    ax.plot(n, med, marker=mk, color=color, label=label)
ax.text(n[-1] + 4, d["botsort_gmc_sparseOptFlow_default"]["200"]["median_ms"] + 1.5, "34 ms", color=INK2, fontsize=10, va="center")
ax.text(n[-1] + 4, d["bytetrack"]["200"]["median_ms"] + 0.5, "31 ms", color=INK2, fontsize=10, va="center")
ax.text(n[-1] + 4, d["botsort_gmc_none"]["200"]["median_ms"] - 2.0, "27 ms", color=INK2, fontsize=10, va="center")
ax.set_xticks(n)
ax.set_xlim(0, 225)
ax.set_ylim(0, 42)
ax.set_xlabel("Simulated objects per frame")
ax.set_ylabel("tracker.update() time, ms (lower is better)")
ax.set_title("Tracker cost per frame on simulated detections")
ax.legend(loc="upper left")
save(fig, "bytetrack-vs-botsort-speed-by-object-count.png")
