"""Where one frame's time goes for YOLO11s on a laptop CPU, three input sizes (tools/bench/cpu_pipeline_breakdown.py)."""
import matplotlib.pyplot as plt
from style import C, INK2, save

sizes = ["320", "480", "640"]
pre = [0.90, 1.68, 2.74]
inf = [46.42, 86.64, 151.85]
post = [0.97, 1.23, 1.59]
loop = [55.11, 97.03, 166.99]
fps = [18.1, 10.3, 6.0]
other = [round(l - a - b - c, 1) for l, a, b, c in zip(loop, pre, inf, post)]

fig, ax = plt.subplots(figsize=(8.4, 4.2))
y = range(len(sizes))
left = [0] * 3
for vals, color, label in [(pre, C[2], "Preprocess"), (inf, C[0], "Inference"), (post, C[1], "Postprocess"),
                           (other, C[3], "Image decode and Python loop")]:
    ax.barh(list(y), vals, left=left, color=color, height=0.55, label=label)
    left = [a + b for a, b in zip(left, vals)]
for i, (l, f) in enumerate(zip(loop, fps)):
    ax.text(l + 3, i, f"{l:.0f} ms  =  {f:.1f} FPS", va="center", color=INK2, fontsize=10.5)
ax.set_yticks(list(y), [f"{s} x {s}" for s in sizes])
ax.invert_yaxis()
ax.set_xlim(0, 235)
fig.subplots_adjust(bottom=0.27)
ax.set_xlabel("Median time per frame, milliseconds (lower is better)")
ax.set_title("YOLO11s on a Ryzen 5 4600H, PyTorch CPU, one frame at a time")
ax.grid(axis="y", visible=False)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=4, frameon=False, fontsize=9.5)
save(fig, "yolo-cpu-fps-measured-on-a-laptop.png")
