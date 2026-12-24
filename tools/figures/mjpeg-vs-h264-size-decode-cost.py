"""Bitrate and OpenCV decode speed for 4 encodes of a synthetic 720p25 clip (tools/bench/week_suite3_mjpeg_h264.py)."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
from style import C, INK2, save

d = json.loads((Path(__file__).resolve().parents[1] / "bench" / "results_2027-01-04" / "mjpeg_vs_h264.json").read_text())["files"]
keys = ["h264_main_3M", "h264_main_1M", "mjpeg_q3", "mjpeg_q8"]
labels = ["H.264\n3M", "H.264\n1M", "MJPEG\nq3", "MJPEG\nq8"]
cols = [C[0], C[0], C[1], C[1]]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.6, 4.4))
v = [d[k]["mbit_per_s"] for k in keys]
bars = a1.bar(labels, v, color=cols)
for b, x, k in zip(bars, v, keys):
    a1.text(b.get_x() + b.get_width() / 2, x + 0.25, f"{x:.1f}", ha="center", fontsize=10, color=INK2)
a1.set_ylim(0, 14)
a1.set_ylabel("Bitrate, Mbit/s (lower = smaller)")
a1.set_title("Size")
best = [d[k]["decode_fps_best"] for k in keys]
worst = [d[k]["decode_fps_worst"] for k in keys]
bars = a2.bar(labels, best, color=cols, yerr=[[b - w for b, w in zip(best, worst)], [0] * 4], ecolor=INK2, capsize=4)
for b, x in zip(bars, best):
    a2.text(b.get_x() + b.get_width() / 2, x + 8, f"{x:.0f}", ha="center", fontsize=10, color=INK2)
a2.set_ylim(0, 270)
a2.set_ylabel("Decode, frames per s (higher = faster)")
a2.set_title("Decode speed")
fig.suptitle("720p25 synthetic clip, 10 s, read from file with OpenCV", fontweight="bold", fontsize=13)
fig.tight_layout(rect=(0, 0, 1, 0.96))
save(fig, "mjpeg-vs-h264-size-decode-cost.png")
