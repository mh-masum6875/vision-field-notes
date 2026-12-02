"""Figure for crop-to-roi-before-inference."""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from style import C, ACCENT, INK2, save

SLUG = "crop-to-roi-before-inference"
fig, ax = plt.subplots(figsize=(9, 5))
ax.set_xlim(0, 1280); ax.set_ylim(720, 0); ax.set_aspect("equal"); ax.grid(False)
ax.add_patch(Rectangle((0, 0), 1280, 720, fill=False, ec=INK2, lw=1.5))
ax.add_patch(Rectangle((400, 150), 640, 480, fill=True, fc="#e6f2ef", ec=ACCENT, lw=2.5))
ax.text(410, 135, "ROI crop: x 400, y 150, 640 x 480", color=ACCENT, fontsize=11)
# detection in crop coords (100, 80, 220, 300) -> frame coords
ax.add_patch(Rectangle((500, 230), 120, 220, fill=False, ec=C[0], lw=2.5))
ax.text(505, 222, "correct: crop box + offset", color=C[0], fontsize=10)
ax.add_patch(Rectangle((100, 80), 120, 220, fill=False, ec=C[1], lw=2.5, ls="--"))
ax.text(105, 72, "bug: crop coordinates used as frame coordinates", color=C[1], fontsize=10)
# person cut by crop edge
ax.add_patch(Rectangle((980, 300), 120, 240, fill=False, ec=INK2, lw=1.5, ls=":"))
ax.text(985, 565, "person half outside crop", color=INK2, fontsize=10)
ax.set_title("A box found in the crop must be shifted back into the frame", color=ACCENT)
ax.set_xlabel("x (px)"); ax.set_ylabel("y (px)")
save(fig, f"{SLUG}-offset.png")
