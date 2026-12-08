"""Thread-count and input-size sweeps for one YOLO model on CPU with ONNX Runtime and OpenVINO. Forward pass only."""
import json
import shutil
import statistics
import sys
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
import openvino as ov
from ultralytics import YOLO

weights = Path(sys.argv[1]).resolve()
out_json = Path(sys.argv[2])
WARMUP, RUNS, REPEATS = 5, 40, 3
THREADS = [1, 2, 4, 6, 8, 12]
SIZES = [320, 480, 640]


def timed(fn):
    """Best median of REPEATS short runs, plus the worst one, so background load shows up as a spread."""
    medians = []
    for _ in range(REPEATS):
        for _ in range(WARMUP):
            fn()
        t = []
        for _ in range(RUNS):
            a = time.perf_counter()
            fn()
            t.append((time.perf_counter() - a) * 1000)
        medians.append(statistics.median(t))
    return {"best_median_ms": round(min(medians), 1), "worst_median_ms": round(max(medians), 1)}


def export(size):
    dst = weights.with_name(f"{weights.stem}_{size}.onnx")
    if not dst.exists():
        t0 = time.perf_counter()
        src = Path(YOLO(str(weights)).export(format="onnx", imgsz=size, simplify=False, opset=17))
        shutil.move(src, dst)
        export.seconds[size] = round(time.perf_counter() - t0, 1)
    return dst


export.seconds = {}
rng = np.random.default_rng(0)
core = ov.Core()
res = {"threads": {}, "sizes": {}, "files": {}}

onnx640 = export(640)
x = rng.random((1, 3, 640, 640), dtype=np.float32)
for n in THREADS:
    so = ort.SessionOptions()
    so.intra_op_num_threads = n
    sess = ort.InferenceSession(str(onnx640), so, providers=["CPUExecutionProvider"])
    name = sess.get_inputs()[0].name
    r_ort = timed(lambda: sess.run(None, {name: x}))
    comp = core.compile_model(core.read_model(str(onnx640)), "CPU", {"PERFORMANCE_HINT": "LATENCY", "INFERENCE_NUM_THREADS": n})
    req = comp.create_infer_request()
    r_ov = timed(lambda: req.infer({0: x}))
    res["threads"][n] = {"onnxruntime": r_ort, "openvino": r_ov}
    print("threads", n, r_ort, r_ov, flush=True)

for s in SIZES:
    p = export(s)
    xs = rng.random((1, 3, s, s), dtype=np.float32)
    sess = ort.InferenceSession(str(p), providers=["CPUExecutionProvider"])
    name = sess.get_inputs()[0].name
    out_shape = list(sess.run(None, {name: xs})[0].shape)
    r_ort = timed(lambda: sess.run(None, {name: xs}))
    comp = core.compile_model(core.read_model(str(p)), "CPU", {"PERFORMANCE_HINT": "LATENCY"})
    req = comp.create_infer_request()
    r_ov = timed(lambda: req.infer({0: xs}))
    res["sizes"][s] = {"onnxruntime": r_ort, "openvino": r_ov, "output_shape": out_shape}
    res["files"][s] = {"onnx_mb": round(p.stat().st_size / 1e6, 1), "export_seconds": export.seconds.get(s)}
    print("size", s, out_shape, r_ort, r_ov, flush=True)

out_json.write_text(json.dumps(res, indent=2))
