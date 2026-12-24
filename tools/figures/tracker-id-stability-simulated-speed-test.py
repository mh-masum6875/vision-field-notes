"""ID ratio (distinct ids / true objects) against simulated object speed, 20 objects (tools/bench/week_suite3_trackers.py)."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from style import C, INK2, save

d = json.loads((Path(__file__).resolve().parents[1] / "bench" / "results_2027-01-04" / "trackers.json").read_text())["results"]["speed_stress_id_ratio_20_objects"]
v = ["1.5", "4", "8", "12"]
x = np.arange(len(v)); w = 0.36
fig, ax = plt.subplots(figsize=(8.4, 4.4))
for i, (key, label, color) in enumerate([("bytetrack", "ByteTrack", C[0]), ("botsort_gmc_none", "BoT-SORT, gmc none", C[1])]):
    vals = [d[key][k] for k in v]
    bars = ax.bar(x + (i - 0.5) * w, vals, w, color=color, label=label)
    for b, val in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, val + 0.01, f"{val:.2f}", ha="center", fontsize=10, color=INK2)
ax.axhline(1.0, color="#8a8984", linestyle=":", linewidth=1.2)
ax.set_xticks(x)
ax.set_xticklabels(v)
ax.set_ylim(0.9, 1.25)
ax.set_xlabel("Initial velocity std dev, px per frame (higher = faster objects)")
ax.set_ylabel("Distinct IDs / true objects (1.0 is perfect)")
ax.set_title("Track ID splitting with faster simulated motion, 20 objects")
ax.legend(loc="upper left")
save(fig, "tracker-id-stability-simulated-speed-test.png")
