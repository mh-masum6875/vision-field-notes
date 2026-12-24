"""Charts for the measured sections added to five older posts. Data: tools/bench/results_2026-12-25b (week_suite4.py)."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
from style import C, INK2, save

R = Path(__file__).resolve().parents[1] / "bench" / "results_2026-12-25b"
load = lambda n: json.loads((R / f"{n}.json").read_text())["results"]


def grouped(name, labels, series, ylabel, title, fmt="{:.0f}", log=False):
    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    w = 0.8 / len(series)
    for i, (label, vals) in enumerate(series):
        xs = [k + (i - (len(series) - 1) / 2) * w for k in range(len(labels))]
        ax.bar(xs, vals, w * 0.92, color=C[i], label=label)
        for x, v in zip(xs, vals):
            ax.text(x, v, fmt.format(v), ha="center", va="bottom", fontsize=9, color=INK2)
    ax.set_xticks(range(len(labels)), labels)
    ax.grid(axis="x", visible=False)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    if log:
        ax.set_yscale("log")
    ax.margins(y=0.18)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=2)
    save(fig, name)


s = load("frame_sampling")
ns = (5, 25, 125)
grouped("choosing-a-frame-sampling-interval-for-datasets-measured.png", [f"every {n}th frame" for n in ns],
        [(lab, [s[f"gop250_every{n}"][m]["seconds_median"] for n in ns])
         for m, lab in (("read_all", "read() every frame"), ("grab_then_retrieve", "grab(), retrieve() if kept"), ("seek", "seek to frame"))],
        "Seconds for a 60 s 1080p clip (log scale)", "Time to pull sampled frames, keyframe every 250 frames", "{:.1f}", log=True)

k = load("frame_skipping")
fig, ax = plt.subplots(figsize=(8.4, 4.6))
stride = list(k)
fps = [k[n]["source_fps"] for n in stride]
ax.bar([f"every {n}" if n != "1" else "every frame" for n in stride], fps, color=C[0])
for i, v in enumerate(fps):
    ax.text(i, v, f"{v:.0f}", ha="center", va="bottom", color=INK2, fontsize=10)
ax.axhline(25, color=C[1], linestyle="--", linewidth=1.6, label="25 fps camera")
ax.grid(axis="x", visible=False)
ax.set_ylabel("Source frames handled per second")
ax.set_title("YOLO11n on every Nth frame of a 720p clip, CPU")
ax.legend(loc="upper left")
save(fig, "frame-skipping-and-tracking-measured.png")

c = load("crop_roi")
scales = list(c)
grouped("crop-to-roi-before-inference-measured.png", [f"{c[x]['pasted_height_px']} px tall" for x in scales],
        [(lab, [c[x][key]["best_median_ms"] for x in scales])
         for key, lab in (("full_frame_640", "full frame at 640"), ("roi640_at_640", "crop at 640"),
                          ("roi640_at_480", "crop at 480"), ("roi640_at_320", "crop at 320"))],
        "Best median time per frame, ms", "YOLO11s: full 1080p frame against a 640x640 crop")

t = load("tta")
keys = [f"yolo11{m}_{i}" for m in "ns" for i in ("bus", "zidane", "bus_small")]
grouped("test-time-augmentation-for-detection-measured.png",
        [f"{m} {i}" for m in ("11n", "11s") for i in ("bus", "zidane", "small")],
        [("augment=False", [t[x]["plain"]["best_median_ms"] for x in keys]),
         ("augment=True", [t[x]["augment"]["best_median_ms"] for x in keys])],
        "Best median time per image, ms", "Test-time augmentation on CPU, measured")

o = load("opencv_vs_yolo")
fig, ax = plt.subplots(figsize=(8.4, 3.6))
names = ["Frame difference", "MOG2 background\nsubtraction", "YOLO11n (ONNX, 640)"]
vals = [o[x]["best_median_ms"] for x in ("frame_difference", "mog2_background_subtraction", "yolo11n_onnx_640")]
ax.barh(names[::-1], vals[::-1], color=[C[1], C[0], C[0]])
for i, v in enumerate(vals[::-1]):
    ax.text(v + 1.5, i, f"{v:.0f} ms", va="center", color=INK2, fontsize=10)
ax.grid(axis="y", visible=False)
ax.set_xlim(0, max(vals) * 1.18)
ax.set_xlabel("Best median time per 1280x720 frame, ms")
ax.set_title("Classic OpenCV motion methods and a YOLO detector")
save(fig, "opencv-vs-yolo-measured.png")
