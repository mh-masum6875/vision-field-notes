"""How many CPU threads does one YOLO model need? ONNX Runtime and PyTorch, 640x640, batch 1, forward pass only.
Usage: python cpu_thread_sweep.py weights.pt out.json"""
import json, platform, statistics, sys, time
from pathlib import Path
import numpy as np
import onnxruntime as ort
import torch
from ultralytics import YOLO

weights, out_json = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
THREADS = [1, 2, 3, 4, 6, 8, 12]
WARMUP, RUNS, REPEATS = 5, 30, 3
model = YOLO(str(weights))
onnx_path = Path(model.export(format="onnx", imgsz=640, simplify=False, opset=17))
x = np.random.default_rng(0).random((1, 3, 640, 640), dtype=np.float32)
xt = torch.from_numpy(x)
net = model.model.eval().float().cpu()


def timed(fn):
    meds = []
    for _ in range(REPEATS):
        for _ in range(WARMUP):
            fn()
        t = []
        for _ in range(RUNS):
            a = time.perf_counter(); fn(); t.append((time.perf_counter() - a) * 1000)
        meds.append(statistics.median(t))
    return {"best_median_ms": round(min(meds), 1), "worst_median_ms": round(max(meds), 1)}


res = {"ort": ort.__version__, "torch": torch.__version__, "platform": platform.platform(),
       "logical_cpus": __import__("os").cpu_count(), "onnxruntime": {}, "pytorch": {}}
for n in THREADS:
    so = ort.SessionOptions(); so.intra_op_num_threads = n; so.inter_op_num_threads = 1
    sess = ort.InferenceSession(str(onnx_path), so, providers=["CPUExecutionProvider"])
    name = sess.get_inputs()[0].name
    res["onnxruntime"][str(n)] = timed(lambda: sess.run(None, {name: x}))
    torch.set_num_threads(n)
    with torch.inference_mode():
        res["pytorch"][str(n)] = timed(lambda: net(xt))
    print(n, res["onnxruntime"][str(n)], res["pytorch"][str(n)], flush=True)
out_json.write_text(json.dumps(res, indent=1))
