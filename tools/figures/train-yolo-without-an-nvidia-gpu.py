from style import C, save
from boxes import canvas, box, arrow

fig, ax = canvas(80, 42)
box(ax, 22, 33, 36, 7, "What hardware do you have?", color=C[6])
opts = [("Apple Silicon\nMac", "device=mps", C[0]), ("AMD card\non Linux", "ROCm build\nthen device=0", C[1]),
        ("No suitable\nGPU", "Kaggle or Colab\nnotebook", C[2]), ("Only checking\nthe dataset", "device=cpu\nfor a few epochs", C[3])]
for i, (head, how, color) in enumerate(opts):
    x = 1 + i * 20
    arrow(ax, 40, 33, x + 9, 27.2)
    box(ax, x, 17, 18, 10, head, color=color, size=10.5)
    arrow(ax, x + 9, 17, x + 9, 13.2)
    box(ax, x, 3, 18, 10, how.split("\n")[0], "\n".join(how.split("\n")[1:]), color=color, size=10.5)
save(fig, "train-yolo-without-nvidia-options.png")
