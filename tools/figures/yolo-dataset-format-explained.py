"""Figures for yolo-dataset-format-explained."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from style import C, ACCENT, INK, INK2, save

SLUG = "yolo-dataset-format-explained"


def box(ax, x, y, w, h, title, lines, color, fs=13):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=color + "1f", ec=color, lw=1.8))
    ax.text(x + w / 2, y + h - 0.32, title, ha="center", va="center", fontsize=fs + 1, weight="bold", color=INK)
    for i, line in enumerate(lines):
        ax.text(x + w / 2, y + h - 0.75 - i * 0.36, line, ha="center", va="center", fontsize=fs - 1.5, color=INK2)


def arrow(ax, p, q):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1.8, mutation_scale=18))


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    return fig, ax


fig, ax = canvas(11, 6.6)
ax.text(5.5, 6.25, "A YOLO label is the box centre and size, as fractions of the image",
        ha="center", fontsize=15, weight="bold", color=ACCENT)
ix, iy, iw, ih = 1.2, 1.75, 6.0, 3.9          # the image
bx, by, bw, bh = 3.6, 2.5, 2.4, 2.2           # the box
cx, cy = bx + bw / 2, by + bh / 2
ax.add_patch(Rectangle((ix, iy), iw, ih, fc="#f6f8f7", ec="#8a8984", lw=1.8))
ax.text(ix + 0.08, iy + ih + 0.12, "(0, 0)", fontsize=11, color=INK2)
ax.text(ix + iw - 0.08, iy - 0.28, "(1, 1)", fontsize=11, color=INK2, ha="right")
ax.add_patch(Rectangle((bx, by), bw, bh, fc=C[2] + "1f", ec=C[2], lw=2.4))
ax.plot([cx], [cy], "o", color=C[1], ms=9)
ax.plot([ix, cx], [cy, cy], "--", color=C[1], lw=1.5)
ax.plot([cx, cx], [iy + ih, cy], "--", color=C[1], lw=1.5)
ax.text((ix + cx) / 2, cy + 0.13, "x_center", ha="center", fontsize=12, color=C[1])
ax.text(cx + 0.1, (iy + ih + cy) / 2 + 0.25, "y_center", ha="left", fontsize=12, color=C[1])
ax.annotate("", xy=(bx, by - 0.22), xytext=(bx + bw, by - 0.22), arrowprops=dict(arrowstyle="<->", color=C[0], lw=1.6))
ax.text(cx, by - 0.5, "width", ha="center", fontsize=12, color=C[0])
ax.annotate("", xy=(bx + bw + 0.22, by), xytext=(bx + bw + 0.22, by + bh), arrowprops=dict(arrowstyle="<->", color=C[0], lw=1.6))
ax.text(bx + bw + 0.34, cy, "height", ha="left", va="center", fontsize=12, color=C[0])
box(ax, 7.6, 3.55, 3.1, 1.9, "Divide by image size",
    ["x_center, width  /  image width", "y_center, height  /  image height", "every value ends up in 0 to 1"], "#8a8984", fs=11.5)
label = f"0  {(cx - ix) / iw:.3f}  {(iy + ih - cy) / ih:.3f}  {bw / iw:.3f}  {bh / ih:.3f}"
ax.text(5.5, 0.95, label, ha="center", fontsize=16, family="monospace", color=INK,
        bbox=dict(boxstyle="round,pad=0.45", fc=C[6] + "1f", ec=C[6], lw=1.8))
ax.text(5.5, 0.3, "class   x_center   y_center   width   height", ha="center", fontsize=12, color=INK2)
save(fig, f"{SLUG}-box.png")
