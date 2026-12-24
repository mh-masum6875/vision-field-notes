"""OpenVINO latency hint vs throughput hint, YOLO11s 640 (tools/bench/week_suite3_openvino.py)."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
from style import C, INK2, save

R = json.loads((Path(__file__).resolve().parents[1] / "bench" / "results_2027-01-04" / "ov_hints.json").read_text())["results"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.4))

# left: one image at a time
names = ["Latency hint", "Throughput hint"]
keys = ["latency_hint_single", "throughput_hint_single"]
cols = [C[0], C[1]]
for i, k in enumerate(keys):
    b, wo = R[k]["best_median_ms"], R[k]["worst_median_ms"]
    a1.bar(i, b, 0.55, color=cols[i])
    a1.vlines(i, b, wo, color="#0b0b0b", linewidth=1.6)
    a1.hlines(wo, i - 0.1, i + 0.1, color="#0b0b0b", linewidth=1.6)
    a1.text(i, wo + 3, f"{b:.0f} ms", ha="center", fontsize=11, color=INK2)
a1.set_xticks([0, 1]); a1.set_xticklabels(names)
a1.set_ylim(0, 215)
a1.set_ylabel("Median latency of one image, ms (lower is better)")
a1.set_title("One image at a time", fontsize=12)
a1.grid(axis="x", visible=False)

# right: many images, three repeats each
series = [("latency_hint_queue1_images_per_s", "Latency hint,\n1 request in flight"),
          ("throughput_hint_async_images_per_s", "Throughput hint,\n4 requests in flight")]
for i, (k, lab) in enumerate(series):
    v = R[k]
    a2.bar(i, sum(v) / len(v), 0.55, color=cols[i], alpha=0.35)
    a2.scatter([i] * len(v), v, color=cols[i], zorder=3, s=45, edgecolor="white")
    a2.text(i, max(v) + 0.5, f"{min(v):.1f} to {max(v):.1f}", ha="center", fontsize=11, color=INK2)
a2.set_xticks([0, 1]); a2.set_xticklabels([s[1] for s in series])
a2.set_ylim(0, 15.5)
a2.set_ylabel("Images per second (higher is better)")
a2.set_title("A stream of 60 images", fontsize=12)
a2.grid(axis="x", visible=False)
fig.suptitle("OpenVINO performance hints, YOLO11s at 640 x 640, Ryzen 5 4600H", fontsize=14, fontweight="bold", y=1.02)
fig.text(0.5, -0.03, "Left: bar = best of three medians, tick = worst. Right: bar = mean, dots = the three repeats.", ha="center", color=INK2, fontsize=10)
fig.tight_layout()
save(fig, "openvino-performance-hints-latency-vs-throughput.png")
