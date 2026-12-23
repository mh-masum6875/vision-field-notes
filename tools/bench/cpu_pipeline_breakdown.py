"""Where does the time go for one YOLO model on CPU? Splits Ultralytics' per-frame time into
preprocess, inference and postprocess, and adds image decode time and the full loop time.
Usage: python cpu_pipeline_breakdown.py weights.pt out.json
Uses the bus.jpg image that ships with Ultralytics, read from disk each frame (JPEG decode included)."""
import json
import platform
import statistics
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import torch
import ultralytics
from ultralytics import YOLO

weights, out_json = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
img_path = Path(ultralytics.__file__).parent / "assets" / "bus.jpg"
WARMUP, RUNS = 10, 100
SIZES = [320, 480, 640]
torch.set_num_threads(torch.get_num_threads())

model = YOLO(str(weights))
res = {"ultralytics": ultralytics.__version__, "torch": torch.__version__, "threads": torch.get_num_threads(),
       "platform": platform.platform(), "processor": platform.processor(), "image": img_path.name,
       "image_shape": list(cv2.imread(str(img_path)).shape), "runs": RUNS, "sizes": {}}

# JPEG decode alone
t = []
for _ in range(RUNS):
    a = time.perf_counter()
    cv2.imread(str(img_path))
    t.append((time.perf_counter() - a) * 1000)
res["decode_ms_median"] = round(statistics.median(t), 2)

for s in SIZES:
    for _ in range(WARMUP):
        model.predict(cv2.imread(str(img_path)), imgsz=s, device="cpu", verbose=False)
    pre, inf, post, loop, ndet = [], [], [], [], []
    for _ in range(RUNS):
        a = time.perf_counter()
        frame = cv2.imread(str(img_path))
        r = model.predict(frame, imgsz=s, device="cpu", verbose=False)[0]
        loop.append((time.perf_counter() - a) * 1000)
        pre.append(r.speed["preprocess"]); inf.append(r.speed["inference"]); post.append(r.speed["postprocess"])
        ndet.append(len(r.boxes))
    m = statistics.median
    res["sizes"][str(s)] = {"preprocess_ms": round(m(pre), 2), "inference_ms": round(m(inf), 2),
                            "postprocess_ms": round(m(post), 2), "loop_ms": round(m(loop), 2),
                            "loop_p95_ms": round(sorted(loop)[int(0.95 * RUNS) - 1], 2),
                            "inference_only_fps": round(1000 / m(inf), 1), "loop_fps": round(1000 / m(loop), 1),
                            "detections": int(m(ndet))}
    print(s, res["sizes"][str(s)], flush=True)
out_json.write_text(json.dumps(res, indent=1))
