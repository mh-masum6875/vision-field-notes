from style import C, save
from boxes import canvas, box, arrow

fig, ax = canvas(80, 46)
box(ax, 27, 37, 26, 8, "model.onnx", "the exchange format", color=C[6])
paths = [("ONNX Runtime", "default CPU\nor CUDA provider", "Many kinds\nof hardware", C[0]),
         ("ONNX Runtime", "with the OpenVINO\nprovider", "Intel hardware", C[2]),
         ("OpenVINO", "reads ONNX or its\nown .xml + .bin", "Intel CPU, iGPU,\nNPU", C[1])]
for i, (t, s, hw, color) in enumerate(paths):
    x = 2 + i * 26.5
    arrow(ax, 40, 37, x + 11.5, 29.2)
    box(ax, x, 17, 23, 12, t, s, color=color)
    arrow(ax, x + 11.5, 17, x + 11.5, 11.2)
    box(ax, x, 2, 23, 9, hw, color=color, size=10.5)
save(fig, "onnx-vs-openvino-runtime-paths.png")
