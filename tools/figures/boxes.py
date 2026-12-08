"""Small helpers for box-and-arrow diagrams."""
from matplotlib.patches import FancyBboxPatch
from style import plt, INK, INK2, SURFACE


def canvas(w, h):
    """A blank canvas whose units are tenths of an inch."""
    fig, ax = plt.subplots(figsize=(w / 10, h / 10))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    fig.subplots_adjust(0, 0, 1, 1)
    return fig, ax


def box(ax, x, y, w, h, title, sub="", color="#2a78d6", size=11):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2",
                                fc=color + "14", ec=color, lw=1.6))
    cx, cy = x + w / 2, y + h / 2
    if sub:
        lines = sub.count("\n") + 1
        ax.text(cx, cy + 0.9 * lines + 0.2, title, ha="center", va="center", fontsize=size, weight="bold", color=INK)
        ax.text(cx, cy - 1.3, sub, ha="center", va="center", fontsize=size - 2, color=INK2, linespacing=1.4)
    else:
        ax.text(cx, cy, title, ha="center", va="center", fontsize=size, weight="bold", color=INK)


def arrow(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1.4, shrinkA=0, shrinkB=0))
