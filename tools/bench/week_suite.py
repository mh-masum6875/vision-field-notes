"""Eight CPU timing experiments for the blog, run one after another so they do not disturb each other.
Usage: python week_suite.py workdir outdir [name,name,...]
workdir receives weights, exports and test clips. Every experiment writes outdir/<name>.json.
Medians of several repeats; best and worst repeat are kept so noise is visible."""
import json, os, platform, statistics, subprocess, sys, time
from pathlib import Path
import cv2, numpy as np, onnxruntime as ort, torch, ultralytics
from ultralytics import YOLO

work, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
work.mkdir(parents=True, exist_ok=True); out.mkdir(parents=True, exist_ok=True)
os.chdir(work)
IMG = Path(ultralytics.__file__).parent / "assets" / "bus.jpg"
THREADS = 6
ENV = {"ultralytics": ultralytics.__version__, "onnxruntime": ort.__version__, "torch": torch.__version__,
       "cv2": cv2.__version__, "platform": platform.platform(), "cpu": "Ryzen 5 4600H (6 cores / 12 threads)", "ort_threads": THREADS}
ONLY = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None


def save(name, data):
    (out / f"{name}.json").write_text(json.dumps({"env": ENV, **data}, indent=1))
    print("saved", name, flush=True)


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
    return {"best_median_ms": round(min(meds), 2), "worst_median_ms": round(max(meds), 2), "p95_ms": round(allt[int(.95 * len(allt)) - 1], 2)}


def sess(path, threads=THREADS):
    so = ort.SessionOptions(); so.intra_op_num_threads = threads; so.inter_op_num_threads = 1
    return ort.InferenceSession(str(path), so, providers=["CPUExecutionProvider"])


def export(weights, imgsz=640, **kw):
    return Path(YOLO(weights).export(format="onnx", imgsz=imgsz, simplify=False, opset=17, **kw))


def rand(b, s):
    return np.random.default_rng(0).random((b, 3, s, s), dtype=np.float32)


def ndet(s, s_in):
    """Detections above 0.25 confidence on bus.jpg (plain resize, no letterbox, no NMS: a rough count of candidate boxes)."""
    img = cv2.cvtColor(cv2.resize(cv2.imread(str(IMG)), (s_in, s_in)), cv2.COLOR_BGR2RGB)
    x = (img.astype(np.float32) / 255).transpose(2, 0, 1)[None]
    o = s.run(None, {s.get_inputs()[0].name: x})[0][0]
    return int((o[4:].max(0) > 0.25).sum()), x


def run(name, fn):
    if ONLY and name not in ONLY:
        return
    t0 = time.time(); print("start", name, flush=True)
    try:
        fn()
    except Exception as e:
        print("FAILED", name, repr(e), flush=True)
    print(name, "took", round(time.time() - t0), "s", flush=True)


def model_sizes():
    res = {}
    for m in ["yolo11n", "yolo11s", "yolo11m", "yolo11l"]:
        p = export(f"{m}.pt"); x = rand(1, 640); s = sess(p); n = s.get_inputs()[0].name
        r = stats(lambda: s.run(None, {n: x})); r["onnx_mb"] = round(p.stat().st_size / 2**20, 1)
        r["params_m"] = round(sum(q.numel() for q in YOLO(f"{m}.pt").model.parameters()) / 1e6, 1)
        c, _ = ndet(s, 640); r["candidates_over_0.25_on_bus_jpg"] = c
        res[m] = r; print(m, r, flush=True)
    save("model_sizes", {"input": 640, "batch": 1, "results": res})


def input_sizes():
    res = {}
    for sz in [320, 416, 480, 640, 800, 960, 1280]:
        p = export("yolo11s.pt", sz); s = sess(p); n = s.get_inputs()[0].name
        c, _ = ndet(s, sz); x = rand(1, sz)
        r = stats(lambda: s.run(None, {n: x}), runs=20); r["candidates_over_0.25_on_bus_jpg"] = c
        res[str(sz)] = r; print(sz, r, flush=True)
    save("input_sizes", {"model": "yolo11s", "results": res})


def batch_sizes():
    p = export("yolo11s.pt", 640, dynamic=True); s = sess(p); n = s.get_inputs()[0].name; res = {}
    for b in [1, 2, 4, 8, 16]:
        x = rand(b, 640); r = stats(lambda: s.run(None, {n: x}), warm=3, runs=10)
        r["per_image_ms_best"] = round(r["best_median_ms"] / b, 2); r["images_per_s"] = round(1000 * b / r["best_median_ms"], 1)
        res[str(b)] = r; print(b, r, flush=True)
    save("batch_sizes", {"model": "yolo11s", "input": 640, "results": res})


def int8():
    from onnxruntime.quantization import quantize_dynamic, QuantType
    p = export("yolo11s.pt"); q = work / "yolo11s_int8.onnx"
    quantize_dynamic(str(p), str(q), weight_type=QuantType.QInt8)
    x = rand(1, 640); res = {}
    for k, path in [("fp32", p), ("int8_dynamic", q)]:
        s = sess(path); n = s.get_inputs()[0].name
        r = stats(lambda: s.run(None, {n: x}), runs=15); r["file_mb"] = round(path.stat().st_size / 2**20, 1)
        c, xi = ndet(s, 640); r["candidates_over_0.25_on_bus_jpg"] = c
        res[k] = r; print(k, r, flush=True)
    a = sess(p).run(None, {"images": xi})[0][0]; b = sess(q).run(None, {"images": xi})[0][0]
    res["max_abs_output_diff"] = float(np.abs(a - b).max()); res["mean_abs_output_diff"] = float(np.abs(a - b).mean())
    save("int8_dynamic", {"model": "yolo11s", "results": res})


def nms_cost():
    m = YOLO("yolo11s.pt"); img = cv2.imread(str(IMG)); res = {}
    for conf in [0.5, 0.25, 0.1, 0.01, 0.001]:
        for _ in range(5):
            m.predict(img, conf=conf, device="cpu", imgsz=640, verbose=False)
        inf, post, nb = [], [], []
        for _ in range(40):
            r = m.predict(img, conf=conf, device="cpu", imgsz=640, verbose=False)[0]
            inf.append(r.speed["inference"]); post.append(r.speed["postprocess"]); nb.append(len(r.boxes))
        res[str(conf)] = {"postprocess_ms_median": round(statistics.median(post), 2), "postprocess_ms_max": round(max(post), 2),
                          "inference_ms_median": round(statistics.median(inf), 1), "boxes_median": int(statistics.median(nb))}
        print(conf, res[str(conf)], flush=True)
    save("nms_cost", {"model": "yolo11s", "imgsz": 640, "device": "cpu (PyTorch)", "image": "bus.jpg", "results": res})


def preprocess_cost():
    big = cv2.imread(str(IMG)); res = {}
    for label, shape in [("720p", (720, 1280)), ("1080p", (1080, 1920)), ("4K", (2160, 3840))]:
        f = cv2.resize(big, (shape[1], shape[0]))
        for nm, interp in [("nearest", cv2.INTER_NEAREST), ("linear", cv2.INTER_LINEAR), ("area", cv2.INTER_AREA), ("cubic", cv2.INTER_CUBIC)]:
            res[f"{label}_resize_to_640x360_{nm}"] = stats(lambda: cv2.resize(f, (640, 360), interpolation=interp), warm=10, runs=100)["best_median_ms"]
        ok, jpg = cv2.imencode(".jpg", f, [cv2.IMWRITE_JPEG_QUALITY, 90]); ok, png = cv2.imencode(".png", f)
        res[f"{label}_jpeg_decode"] = stats(lambda: cv2.imdecode(jpg, 1), warm=3, runs=30)["best_median_ms"]
        res[f"{label}_png_decode"] = stats(lambda: cv2.imdecode(png, 1), warm=3, runs=15)["best_median_ms"]
        res[f"{label}_jpeg_kb"] = round(len(jpg) / 1024); res[f"{label}_png_kb"] = round(len(png) / 1024)
    s = cv2.resize(big, (640, 640))
    res["bgr2rgb_640"] = stats(lambda: cv2.cvtColor(s, cv2.COLOR_BGR2RGB), warm=10, runs=200)["best_median_ms"]
    res["to_float_chw_640"] = stats(lambda: (s.astype(np.float32) / 255).transpose(2, 0, 1)[None].copy(), warm=10, runs=100)["best_median_ms"]
    save("preprocess_cost", {"note": "bus.jpg upscaled to each frame size (not a real camera frame)", "results": res})


def make_clips():
    clips = {}
    for name, (w, h), codec, br in [("360p_h264", (640, 360), "libx264", "1M"), ("720p_h264", (1280, 720), "libx264", "3M"),
                                    ("1080p_h264", (1920, 1080), "libx264", "6M"), ("1080p_h265", (1920, 1080), "libx265", "6M")]:
        p = work / f"{name}.mp4"
        if not p.exists():
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"testsrc2=size={w}x{h}:rate=25:duration=12",
                            "-c:v", codec, "-pix_fmt", "yuv420p", "-b:v", br, str(p)], check=True)
        clips[name] = p
    return clips


def video_decode():
    clips = make_clips(); res = {}
    for name, p in clips.items():
        r = {}
        for mode in ["read_only", "read_and_resize_640x360"]:
            fps = []
            for _ in range(3):
                cap = cv2.VideoCapture(str(p)); n = 0; a = time.perf_counter()
                while True:
                    ok, f = cap.read()
                    if not ok:
                        break
                    if mode != "read_only":
                        cv2.resize(f, (640, 360))
                    n += 1
                fps.append(n / (time.perf_counter() - a)); cap.release()
            r[mode + "_fps_best"] = round(max(fps), 1); r[mode + "_fps_worst"] = round(min(fps), 1)
        r["frames"] = n; r["file_mb"] = round(p.stat().st_size / 2**20, 2); res[name] = r; print(name, r, flush=True)
    save("video_decode", {"clips": "ffmpeg testsrc2 test pattern, 12 s at 25 fps; not camera footage", "results": res})


def threaded_pipeline():
    import queue, threading
    p = make_clips()["1080p_h264"]
    onnx = export("yolo11s.pt", 480); s = sess(onnx, 4); n = s.get_inputs()[0].name; res = {}

    def prep(f):
        return (cv2.cvtColor(cv2.resize(f, (480, 480)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255).transpose(2, 0, 1)[None]

    def seq():
        cap = cv2.VideoCapture(str(p)); k = 0; a = time.perf_counter()
        while True:
            ok, f = cap.read()
            if not ok:
                break
            s.run(None, {n: prep(f)}); k += 1
        return k / (time.perf_counter() - a)

    def thr():
        q = queue.Queue(maxsize=8); done = object()

        def prod():
            cap = cv2.VideoCapture(str(p))
            while True:
                ok, f = cap.read()
                if not ok:
                    break
                q.put(prep(f))
            q.put(done)
        t = threading.Thread(target=prod); t.start(); k = 0; a = time.perf_counter()
        while True:
            x = q.get()
            if x is done:
                break
            s.run(None, {n: x}); k += 1
        t.join(); return k / (time.perf_counter() - a)

    seq(); thr()
    res["sequential_fps"] = [round(seq(), 1) for _ in range(3)]
    res["threaded_decode_fps"] = [round(thr(), 1) for _ in range(3)]
    print(res, flush=True)
    save("threaded_pipeline", {"model": "yolo11s at 480", "ort_threads": 4, "clip": "1080p H.264 test pattern, 12 s, 300 frames", "results": res})


for nm, f in [("model_sizes", model_sizes), ("input_sizes", input_sizes), ("batch_sizes", batch_sizes), ("int8_dynamic", int8),
              ("nms_cost", nms_cost), ("preprocess_cost", preprocess_cost), ("video_decode", video_decode), ("threaded_pipeline", threaded_pipeline)]:
    run(nm, f)
print("ALL DONE", flush=True)
