"""Time one YOLO model on CPU through PyTorch, ONNX Runtime and OpenVINO. Forward pass only, 640x640, batch 1."""
import json
import platform
import statistics
import sys
import time
from pathlib import Path

import numpy as np
import torch

weights = Path(sys.argv[1]).resolve()
out_json = Path(sys.argv[2])
WARMUP, RUNS = 20, 200

from ultralytics import YOLO
import ultralytics

model = YOLO(str(weights))
onnx_path = Path(model.export(format="onnx", imgsz=640, simplify=False, opset=17))

rng = np.random.default_rng(0)
x = rng.random((1, 3, 640, 640), dtype=np.float32)


def timed(fn):
    for _ in range(WARMUP):
        fn()
    t = []
    for _ in range(RUNS):
        a = time.perf_counter()
        fn()
        t.append((time.perf_counter() - a) * 1000)
    t.sort()
    return {"median_ms": round(statistics.median(t), 2), "p95_ms": round(t[int(0.95 * len(t)) - 1], 2),
            "min_ms": round(t[0], 2), "fps_median": round(1000 / statistics.median(t), 1)}


res = {}
# PyTorch
net = YOLO(str(weights)).model.eval()
xt = torch.from_numpy(x)
with torch.inference_mode():
    ref = net(xt)
    ref = (ref[0] if isinstance(ref, (list, tuple)) else ref).numpy()
    res["pytorch"] = timed(lambda: net(xt))

# ONNX Runtime
import onnxruntime as ort

sess = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])
name = sess.get_inputs()[0].name
o = sess.run(None, {name: x})[0]
res["onnxruntime"] = timed(lambda: sess.run(None, {name: x}))
res["onnxruntime"]["max_abs_diff_vs_pytorch"] = float(np.abs(o - ref).max())

# OpenVINO reading the same ONNX file
import openvino as ov

core = ov.Core()
for hint in ("LATENCY", "THROUGHPUT"):
    comp = core.compile_model(core.read_model(str(onnx_path)), "CPU", {"PERFORMANCE_HINT": hint})
    req = comp.create_infer_request()
    o2 = req.infer({0: x})[comp.output(0)]
    key = f"openvino_{hint.lower()}"
    res[key] = timed(lambda: req.infer({0: x}))
    res[key]["max_abs_diff_vs_pytorch"] = float(np.abs(o2 - ref).max())

meta = {"weights": weights.name, "onnx_mb": round(onnx_path.stat().st_size / 1e6, 1), "runs": RUNS, "warmup": WARMUP,
        "torch": torch.__version__, "torch_threads": torch.get_num_threads(), "ultralytics": ultralytics.__version__,
        "onnxruntime": ort.__version__, "openvino": ov.__version__, "python": platform.python_version(),
        "cpu": platform.processor(), "os": platform.platform()}
out_json.write_text(json.dumps({"meta": meta, "results": res}, indent=2))
print(json.dumps({"meta": meta, "results": res}, indent=2))
