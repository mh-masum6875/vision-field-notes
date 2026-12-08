from style import C, INK2, save
from boxes import canvas, box, arrow

fig, ax = canvas(80, 22)
steps = [("Read", "grab frames", C[0]), ("Prepare", "resize, crop", C[0]), ("Detect", "find objects", C[1]),
         ("Track", "give IDs", C[2]), ("Draw", "boxes, video", C[0])]
for i, (t, s, color) in enumerate(steps):
    x = 1 + i * 16
    box(ax, x, 9, 13, 10, t, s, color=color)
    if i < 4:
        arrow(ax, x + 13, 14, x + 16, 14)
for x, label, color in ((14, "OpenCV", C[0]), (39.5, "YOLO", C[1]), (55.5, "Tracker", C[2]), (71.5, "OpenCV", C[0])):
    ax.text(x, 4.5, label, ha="center", fontsize=11, weight="bold", color=color)
save(fig, "opencv-vs-yolo-roles.png")
