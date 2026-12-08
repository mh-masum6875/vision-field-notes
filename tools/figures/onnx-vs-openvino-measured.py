"""Median forward-pass latency of YOLO11s on one laptop CPU, two runs per runtime."""
import matplotlib.pyplot as plt
from style import C, INK2, save

names = ["PyTorch 2.15", "ONNX Runtime 1.32\n(CPU provider)", "OpenVINO 2026.5\n(LATENCY hint)", "OpenVINO 2026.5\n(THROUGHPUT hint)"]
run1 = [161.1, 117.9, 70.8, 143.6]
run2 = [161.5, 115.8, 87.2, 134.8]

fig, ax = plt.subplots(figsize=(8.4, 4.2))
y = range(len(names))
ax.barh([i - 0.19 for i in y], run1, height=0.36, color=C[0], label="Run 1")
ax.barh([i + 0.19 for i in y], run2, height=0.36, color=C[1], label="Run 2")
for i, (a, b) in enumerate(zip(run1, run2)):
    ax.text(a + 2, i - 0.19, f"{a:.0f} ms", va="center", color=INK2, fontsize=10.5)
    ax.text(b + 2, i + 0.19, f"{b:.0f} ms", va="center", color=INK2, fontsize=10.5)
ax.set_yticks(list(y), names)
ax.invert_yaxis()
ax.set_xlim(0, 215)
ax.set_xlabel("Median latency per 640x640 frame, milliseconds (lower is better)")
ax.set_title("YOLO11s forward pass on a Ryzen 5 4600H, batch 1")
ax.grid(axis="y", visible=False)
ax.legend(loc="center right")
save(fig, "onnx-vs-openvino-measured.png")
