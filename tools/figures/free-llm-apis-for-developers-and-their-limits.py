from style import C, CRIT, GOOD, save
from boxes import canvas, box, arrow

fig, ax = canvas(80, 30)
box(ax, 1, 10, 18, 10, "Camera", "video, faces", color=C[6])
box(ax, 27, 10, 22, 10, "Your machine", "YOLO detects\nlocally", color=GOOD)
box(ax, 58, 10, 21, 10, "Free LLM API", "writes the\nsummary", color=C[1])
arrow(ax, 19, 15, 27, 15)
arrow(ax, 49, 15, 58, 15)
ax.text(53.5, 22, "counts and\ntimestamps only", ha="center", fontsize=10, color=GOOD, linespacing=1.4)
ax.text(40, 4, "Video, faces and identities stay on your side.", ha="center", fontsize=11, color=CRIT)
save(fig, "free-llm-apis-keep-video-local.png")
