"""OpenCV VideoCapture decode speed on ffmpeg test-pattern clips (tools/bench/week_suite.py, results_2026-12-25/video_decode.json)."""
import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from style import C, INK2, save

d = json.loads((Path(__file__).resolve().parents[1] / "bench" / "results_2026-12-25" / "video_decode.json").read_text())["results"]
keys = ["360p_h264", "720p_h264", "1080p_h264", "1080p_h265"]
labels = ["360p\nH.264", "720p\nH.264", "1080p\nH.264", "1080p\nH.265"]
x = np.arange(len(keys)); w = 0.38
fig, ax = plt.subplots(figsize=(8.4, 4.6))
for off, mode, label, color in [(-w / 2, "read_only", "read only", C[0]), (w / 2, "read_and_resize_640x360", "read + resize to 640x360", C[1])]:
    best = np.array([d[k][mode + "_fps_best"] for k in keys]); worst = np.array([d[k][mode + "_fps_worst"] for k in keys])
    ax.bar(x + off, best, w, color=color, label=label, yerr=[best - worst, np.zeros(len(keys))], error_kw=dict(ecolor="#52514e", capsize=3, lw=1))
    for xi, b in zip(x + off, best):
        ax.text(xi, b * 1.08, f"{b:.0f}", ha="center", fontsize=10, color=INK2)
ax.set_yscale("log"); ax.set_ylim(50, 4000)
ax.set_xticks(x); ax.set_xticklabels(labels)
ax.set_ylabel("Frames per second, log scale (higher is better)")
ax.set_title("OpenCV decode speed on a Ryzen 5 4600H")
ax.legend(loc="upper right")
save(fig, "opencv-video-decode-speed-h264-h265.png")
