"""Three more CPU experiments: cold start and memory, ONNX Runtime graph optimisation levels, PyTorch against ONNX Runtime by model size.
Usage: python week_suite2.py workdir outdir      (run after week_suite.py so the weights and exports already exist)"""
import gc, json, os, platform, statistics, subprocess, sys, time
from pathlib import Path
import cv2, numpy as np, onnxruntime as ort, psutil, torch, ultralytics
from ultralytics import YOLO

work, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
os.chdir(work)
ENV = {"ultralytics": ultralytics.__version__, "onnxruntime": ort.__version__, "torch": torch.__version__,
       "platform": platform.platform(), "cpu": "Ryzen 5 4600H (6 cores / 12 threads)"}


def save(name, data):
    (out / f"{name}.json").write_text(json.dumps({"env": ENV, **data}, indent=1)); print("saved", name, flush=True)


def stats(fn, warm=5, runs=30, repeats=3):
    meds = []
    for _ in range(repeats):
        for _ in range(warm):
            fn()
        t = []
        for _ in range(runs):
            a = time.perf_counter(); fn(); t.append((time.perf_counter() - a) * 1000)
        meds.append(statistics.median(t))
    return {"best_median_ms": round(min(meds), 1), "worst_median_ms": round(max(meds), 1)}


x = np.random.default_rng(0).random((1, 3, 640, 640), dtype=np.float32)


def rss_mb():
    return psutil.Process().memory_info().rss / 2**20


def cold_start():
    """Each model measured in a fresh child process: time to create the session, first run, second run, and resident memory."""
    code = r'''
import sys, time, json, numpy as np, onnxruntime as ort, psutil
p = sys.argv[1]
x = np.random.default_rng(0).random((1, 3, 640, 640), dtype=np.float32)
proc = psutil.Process(); base = proc.memory_info().rss / 2**20
so = ort.SessionOptions(); so.intra_op_num_threads = 6; so.inter_op_num_threads = 1
a = time.perf_counter(); s = ort.InferenceSession(p, so, providers=["CPUExecutionProvider"]); load = (time.perf_counter() - a) * 1000
n = s.get_inputs()[0].name
a = time.perf_counter(); s.run(None, {n: x}); first = (time.perf_counter() - a) * 1000
a = time.perf_counter(); s.run(None, {n: x}); second = (time.perf_counter() - a) * 1000
for _ in range(5): s.run(None, {n: x})
print(json.dumps({"session_create_ms": round(load), "first_run_ms": round(first), "second_run_ms": round(second),
                  "rss_after_mb": round(proc.memory_info().rss / 2**20), "rss_before_mb": round(base)}))
'''
    res = {}
    for m in ["yolo11n", "yolo11s", "yolo11m", "yolo11l"]:
        reps = []
        for _ in range(3):
            o = subprocess.run([sys.executable, "-c", code, str(work / f"{m}.onnx")], capture_output=True, text=True)
            reps.append(json.loads(o.stdout.strip().splitlines()[-1]))
        res[m] = {k: [r[k] for r in reps] for k in reps[0]}; print(m, res[m], flush=True)
    save("cold_start", {"results": res})


def graph_opt():
    res = {}
    for lvl, name in [(ort.GraphOptimizationLevel.ORT_DISABLE_ALL, "disable_all"), (ort.GraphOptimizationLevel.ORT_ENABLE_BASIC, "basic"),
                      (ort.GraphOptimizationLevel.ORT_ENABLE_EXTENDED, "extended"), (ort.GraphOptimizationLevel.ORT_ENABLE_ALL, "all_default")]:
        so = ort.SessionOptions(); so.intra_op_num_threads = 6; so.inter_op_num_threads = 1; so.graph_optimization_level = lvl
        s = ort.InferenceSession(str(work / "yolo11s.onnx"), so, providers=["CPUExecutionProvider"]); n = s.get_inputs()[0].name
        res[name] = stats(lambda: s.run(None, {n: x}), runs=20); print(name, res[name], flush=True)
    so = ort.SessionOptions(); so.intra_op_num_threads = 6; so.inter_op_num_threads = 1; so.execution_mode = ort.ExecutionMode.ORT_PARALLEL
    s = ort.InferenceSession(str(work / "yolo11s.onnx"), so, providers=["CPUExecutionProvider"]); n = s.get_inputs()[0].name
    res["parallel_execution_mode"] = stats(lambda: s.run(None, {n: x}), runs=20)
    so = ort.SessionOptions(); so.intra_op_num_threads = 6; so.inter_op_num_threads = 1; so.add_session_config_entry("session.intra_op.allow_spinning", "0")
    s = ort.InferenceSession(str(work / "yolo11s.onnx"), so, providers=["CPUExecutionProvider"]); n = s.get_inputs()[0].name
    res["spinning_off"] = stats(lambda: s.run(None, {n: x}), runs=20)
    print(res["parallel_execution_mode"], res["spinning_off"], flush=True)
    save("graph_opt", {"model": "yolo11s", "results": res})


def torch_vs_ort():
    res = {}
    xt = torch.from_numpy(x)
    for m in ["yolo11n", "yolo11s", "yolo11m"]:
        net = YOLO(f"{m}.pt").model.eval().float().cpu(); torch.set_num_threads(6)
        with torch.inference_mode():
            t = stats(lambda: net(xt), runs=15)
        so = ort.SessionOptions(); so.intra_op_num_threads = 6; so.inter_op_num_threads = 1
        s = ort.InferenceSession(str(work / f"{m}.onnx"), so, providers=["CPUExecutionProvider"]); n = s.get_inputs()[0].name
        o = stats(lambda: s.run(None, {n: x}), runs=15)
        res[m] = {"pytorch": t, "onnxruntime": o}; print(m, res[m], flush=True)
    save("torch_vs_ort", {"input": 640, "threads": 6, "results": res})


for f in (cold_start, graph_opt, torch_vs_ort):
    t0 = time.time()
    try:
        f()
    except Exception as e:
        print("FAILED", f.__name__, repr(e), flush=True)
    print(f.__name__, "took", round(time.time() - t0), "s", flush=True)
print("ALL DONE", flush=True)
