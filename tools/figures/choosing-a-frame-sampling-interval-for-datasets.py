"""Figure for choosing-a-frame-sampling-interval-for-datasets."""
import matplotlib.pyplot as plt
from style import C, ACCENT, save

SLUG = "choosing-a-frame-sampling-interval-for-datasets"
secs = [0.5, 1, 2, 5, 10, 30]
frames_per_hour = [3600 / s for s in secs]
fig, ax = plt.subplots(figsize=(8.5, 4.5))
bars = ax.bar([f"every {s:g} s" for s in secs], frames_per_hour, color=C[0])
for b, v in zip(bars, frames_per_hour):
    ax.text(b.get_x() + b.get_width() / 2, v + 80, f"{v:,.0f}", ha="center")
ax.set_ylabel("Frames kept from one hour of video")
ax.set_title("One hour of video, sampled by time (any frame rate)", color=ACCENT)
ax.grid(axis="x", visible=False)
save(fig, f"{SLUG}-frames-per-hour.png")
