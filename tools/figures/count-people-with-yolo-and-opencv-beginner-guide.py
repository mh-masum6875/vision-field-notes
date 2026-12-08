"""Schematic: four steps, and why the foot point matters."""
from matplotlib.patches import Rectangle
from style import C, INK, INK2, CRIT, save
from boxes import canvas, box, arrow

fig, ax = canvas(80, 48)
for i, (t, s, color) in enumerate((("1. Detect", "find people", C[0]), ("2. Track", "keep one ID", C[1]),
                                    ("3. Decide", "crossed the line?", C[2]), ("4. Count", "once per ID", C[3]))):
    box(ax, 1 + i * 20.3, 38, 17, 8, t, s, color=color)
    if i < 3:
        arrow(ax, 18 + i * 20.3, 42, 21.3 + i * 20.3, 42)

# a person seen from an angled camera, just before the feet reach the line
line_y = 12
ax.plot([6, 50], [line_y, line_y], color=CRIT, lw=2.5)
ax.text(33, line_y - 2.8, "counting line on the floor", fontsize=10, color=CRIT)
ax.add_patch(Rectangle((20, 3), 11, 28, fill=False, ec=C[0], lw=2))
ax.text(20, 32.2, "ID 7", fontsize=10, color=C[0], weight="bold")
ax.plot(25.5, 17, "o", color=C[1], ms=10)
ax.plot(25.5, 3, "o", color=C[2], ms=10)
ax.annotate("box centre: already past\nthe line in this view", (26.5, 17), (50, 23), fontsize=10, color=INK,
            arrowprops=dict(arrowstyle="-", color=INK2))
ax.annotate("foot point: where the\nperson actually stands", (26.5, 3), (50, 3), fontsize=10, color=INK,
            arrowprops=dict(arrowstyle="-", color=INK2))
ax.annotate("", xy=(14, 20), xytext=(14, 6), arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1.4))
ax.text(12.5, 13.5, "walking away", rotation=90, va="center", ha="right", fontsize=9, color=INK2)
save(fig, "count-people-line-crossing-steps.png")
