"""OpenVINO vs ONNX Runtime on the same ONNX files, plus OpenVINO thread and hint options.
Usage: python week_suite3_openvino.py modeldir outdir
modeldir must hold yolo11n.onnx, yolo11s.onnx, yolo11m.onnx (640) and yolo11s_320.onnx, yolo11s_480.onnx.
Run it alone: it times CPU work, so nothing else should be running."""
import json, platform, statistics, sys, time
from pathlib import Path
import numpy as np, onnxruntime as ort, openvino as ov

md, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
ENV = {"openvino": ov.__version__, "onnxruntime": ort.__version__, "platform": platform.platform(),
       "cpu": "Ryzen 5 4600H (6 cores / 12 threads)"}


def save(name, d):
    (out / f"{name}.json").write_text(json.dumps({"env": ENV, **d}, indent=1)); print("saved", name, flush=True)


def stats(fn, warm=5, runs=30, repeats=3):
    meds, allt = [], []
    for _ in range(repeats):
        for _ in range(warm):
            fn()
        t = []
        for _ in range(runs):
            a = time.perf_counter(); fn(); t.append((time.perf_counter() - a) * 1000)
        meds.append(statistics.median(t)); allt += t
    allt.sort()
    return {"best_median_ms": round(min(meds), 1), "worst_median_ms": round(max(meds), 1), "p95_ms": round(allt[int(.95 * len(allt)) - 1], 1)}


def x_for(size):
    return np.random.default_rng(0).random((1, 3, size, size), dtype=np.float32)


def ort_sess(p, th=6):
    so = ort.SessionOptions(); so.intra_op_num_threads = th; so.inter_op_num_threads = 1
    return ort.InferenceSession(str(p), so, providers=["CPUExecutionProvider"])


core = ov.Core()


def ov_comp(p, th=6, hint="LATENCY", extra=None):
    cfg = {"PERFORMANCE_HINT": hint, "INFERENCE_NUM_THREADS": th}
    if extra:
        cfg.update(extra)
    t0 = time.perf_counter(); m = core.compile_model(str(p), "CPU", cfg)
    return m, (time.perf_counter() - t0) * 1000


def ov_ort_models():
    res = {}
    for m in ["yolo11n", "yolo11s", "yolo11m"]:
        p = md / f"{m}.onnx"; x = x_for(640)
        s = ort_sess(p); n = s.get_inputs()[0].name
        o = stats(lambda: s.run(None, {n: x}), runs=20)
        c, ct = ov_comp(p); req = c.create_infer_request()
        v = stats(lambda: req.infer({0: x}), runs=20); v["compile_ms"] = round(ct)
        res[m] = {"onnxruntime": o, "openvino": v}; print(m, res[m], flush=True)
    save("ov_vs_ort_models", {"input": 640, "threads": 6, "results": res})


def ov_ort_sizes():
    res = {}
    for sz, f in [(320, "yolo11s_320.onnx"), (480, "yolo11s_480.onnx"), (640, "yolo11s.onnx")]:
        p = md / f; x = x_for(sz)
        s = ort_sess(p); n = s.get_inputs()[0].name
        o = stats(lambda: s.run(None, {n: x}), runs=20)
        c, _ = ov_comp(p); req = c.create_infer_request()
        v = stats(lambda: req.infer({0: x}), runs=20)
        res[str(sz)] = {"onnxruntime": o, "openvino": v}; print(sz, res[str(sz)], flush=True)
    save("ov_vs_ort_sizes", {"model": "yolo11s", "threads": 6, "results": res})


def ov_threads():
    res = {}; p = md / "yolo11s.onnx"; x = x_for(640)
    for th in [1, 2, 3, 4, 6, 8, 12]:
        c, _ = ov_comp(p, th); req = c.create_infer_request()
        res[str(th)] = stats(lambda: req.infer({0: x}), runs=15); print(th, res[str(th)], flush=True)
    save("ov_threads", {"model": "yolo11s", "input": 640, "results": res})


def ov_hints():
    """Latency hint vs throughput hint, and what the throughput hint does to one image and to many in flight."""
    res = {}; p = md / "yolo11s.onnx"; x = x_for(640)
    c, _ = ov_comp(p, 6, "LATENCY"); req = c.create_infer_request()
    res["latency_hint_single"] = stats(lambda: req.infer({0: x}), runs=15)
    res["latency_hint_streams"] = c.get_property("NUM_STREAMS")
    cfg = {"PERFORMANCE_HINT": "THROUGHPUT"}
    t0 = time.perf_counter(); c2 = core.compile_model(str(p), "CPU", cfg); res["throughput_compile_ms"] = round((time.perf_counter() - t0) * 1000)
    res["throughput_hint_streams"] = c2.get_property("NUM_STREAMS")
    res["throughput_hint_optimal_requests"] = c2.get_property("OPTIMAL_NUMBER_OF_INFER_REQUESTS")
    req2 = c2.create_infer_request()
    res["throughput_hint_single"] = stats(lambda: req2.infer({0: x}), runs=15)
    q = ov.AsyncInferQueue(c2, res["throughput_hint_optimal_requests"])
    n_img = 60
    fps = []
    for _ in range(3):
        for _ in range(8):
            q.start_async({0: x})
        q.wait_all()
        a = time.perf_counter()
        for _ in range(n_img):
            q.start_async({0: x})
        q.wait_all(); fps.append(n_img / (time.perf_counter() - a))
    res["throughput_hint_async_images_per_s"] = [round(f, 1) for f in fps]
    # latency-hint model driven the same way, for comparison (one async request at a time vs several)
    q1 = ov.AsyncInferQueue(c, 1)
    fps1 = []
    for _ in range(3):
        a = time.perf_counter()
        for _ in range(n_img):
            q1.start_async({0: x})
        q1.wait_all(); fps1.append(n_img / (time.perf_counter() - a))
    res["latency_hint_queue1_images_per_s"] = [round(f, 1) for f in fps1]
    print(res, flush=True)
    save("ov_hints", {"model": "yolo11s", "input": 640, "results": res})


for f in (ov_ort_models, ov_ort_sizes, ov_threads, ov_hints):
    t0 = time.time()
    try:
        f()
    except Exception as e:
        print("FAILED", f.__name__, repr(e), flush=True)
    print(f.__name__, "took", round(time.time() - t0), "s", flush=True)
print("ALL DONE", flush=True)
