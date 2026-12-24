"""CPU-side timings. Before each experiment it waits (up to 15 minutes) for other programs to go quiet and records the load.
Usage: python month_cpu.py weights_dir coco_dir outdir [names...]"""
import json, os, platform, statistics, subprocess, sys, threading, time
from pathlib import Path
import cv2, numpy as np, onnxruntime as ort, psutil

work, data, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve()
out.mkdir(parents=True, exist_ok=True)
LOAD = {}


def wait_quiet(limit=25, minutes=15):
    end = time.time() + minutes * 60
    while True:
        busy = psutil.cpu_percent(10)
        if busy < limit or time.time() > end:
            return busy


def save(name, data_):
    env = {"opencv": cv2.__version__, "onnxruntime": ort.__version__, "platform": platform.platform(),
           "cpu": "Ryzen 5 4600H (6 cores / 12 threads)", "cpu_busy_percent_before": LOAD.get(name)}
    (out / f"{name}.json").write_text(json.dumps({"env": env, **data_}, indent=1)); print("saved", name, flush=True)


def med(fn, items, repeats=3):
    meds = []
    for _ in range(repeats):
        t = []
        for it in items:
            a = time.perf_counter(); fn(it); t.append((time.perf_counter() - a) * 1000)
        meds.append(statistics.median(t))
    return {"best_median_ms": round(min(meds), 3), "worst_median_ms": round(max(meds), 3)}


def sample_images(n=300):
    files = sorted((data / "val2017").iterdir())[::max(1, 5000 // n)][:n]
    return [cv2.imread(str(f)) for f in files]


def jpeg_quality():
    imgs = sample_images()
    res = {}
    for q in (100, 95, 90, 80, 70, 50, 30, 10):
        enc = [cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, q])[1] for im in imgs]
        res[str(q)] = {"mean_kb": round(float(np.mean([len(e) for e in enc])) / 1024, 1),
                       "mean_psnr_db": round(float(np.mean([cv2.PSNR(a, cv2.imdecode(e, 1)) for a, e in zip(imgs, enc)])), 2),
                       "encode": med(lambda im: cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, q]), imgs),
                       "decode": med(lambda e: cv2.imdecode(e, 1), enc)}
        print(q, res[str(q)], flush=True)
    png = [cv2.imencode(".png", im)[1] for im in imgs]
    res["png"] = {"mean_kb": round(float(np.mean([len(e) for e in png])) / 1024, 1),
                  "encode": med(lambda im: cv2.imencode(".png", im), imgs, 1), "decode": med(lambda e: cv2.imdecode(e, 1), png, 1)}
    webp = [cv2.imencode(".webp", im, [cv2.IMWRITE_WEBP_QUALITY, 80])[1] for im in imgs]
    res["webp80"] = {"mean_kb": round(float(np.mean([len(e) for e in webp])) / 1024, 1),
                     "mean_psnr_db": round(float(np.mean([cv2.PSNR(a, cv2.imdecode(e, 1)) for a, e in zip(imgs, webp)])), 2),
                     "encode": med(lambda im: cv2.imencode(".webp", im, [cv2.IMWRITE_WEBP_QUALITY, 80]), imgs, 1),
                     "decode": med(lambda e: cv2.imdecode(e, 1), webp, 1)}
    save("image_formats", {"images": "300 val2017 photographs", "results": res})


def resize_methods():
    frames = {"1080p": np.random.default_rng(0).integers(0, 255, (1080, 1920, 3), np.uint8),
              "4k": np.random.default_rng(1).integers(0, 255, (2160, 3840, 3), np.uint8)}
    res = {}
    for name, f in frames.items():
        for key, flag in (("nearest", cv2.INTER_NEAREST), ("linear", cv2.INTER_LINEAR), ("area", cv2.INTER_AREA),
                          ("cubic", cv2.INTER_CUBIC), ("lanczos", cv2.INTER_LANCZOS4)):
            res[f"{name}_{key}"] = med(lambda _: cv2.resize(f, (640, 360), interpolation=flag), range(60))
            print(name, key, res[f"{name}_{key}"], flush=True)
    save("resize_methods", {"note": "to 640x360, random pixels", "results": res})


def drawing():
    f = sample_images(1)[0]
    f = cv2.resize(f, (1920, 1080))
    rng = np.random.default_rng(0)
    res = {}
    for n in (1, 10, 50, 200):
        boxes = [(int(rng.integers(0, 1700)), int(rng.integers(20, 900))) for _ in range(n)]

        def boxes_only(_, line=cv2.LINE_8):
            im = f.copy()
            for x, y in boxes:
                cv2.rectangle(im, (x, y), (x + 120, y + 160), (0, 255, 0), 2, line)

        def labelled(_, line=cv2.LINE_8):
            im = f.copy()
            for x, y in boxes:
                cv2.rectangle(im, (x, y), (x + 120, y + 160), (0, 255, 0), 2, line)
                cv2.putText(im, "person 0.87", (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2, line)

        def blended(_):
            im = f.copy(); over = im.copy()
            for x, y in boxes:
                cv2.rectangle(over, (x, y), (x + 120, y + 160), (0, 255, 0), -1)
                cv2.addWeighted(over, 0.3, im, 0.7, 0, im)
        res[str(n)] = {"copy_only": med(lambda _: f.copy(), range(40)), "boxes": med(boxes_only, range(40)),
                       "boxes_and_labels": med(labelled, range(40)),
                       "boxes_and_labels_antialiased": med(lambda i: labelled(i, cv2.LINE_AA), range(40)),
                       "filled_blend_per_box": med(blended, range(8), 1)}
        print(n, res[str(n)], flush=True)
    save("drawing_cost", {"frame": "1920x1080", "results": res})


def parallel_streams():
    clip = work / "month_1080p_h264.mp4"
    if not clip.exists():
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=25:duration=20",
                        "-c:v", "libx264", "-b:v", "6M", "-pix_fmt", "yuv420p", str(clip)], check=True)
    res = {}
    for n in (1, 2, 4, 6, 8, 12, 16):
        counts = [0] * n

        def reader(i):
            c = cv2.VideoCapture(str(clip))
            while c.read()[0]:
                counts[i] += 1
            c.release()
        a = time.perf_counter()
        ts = [threading.Thread(target=reader, args=(i,)) for i in range(n)]
        [t.start() for t in ts]; [t.join() for t in ts]
        s = time.perf_counter() - a
        res[str(n)] = {"seconds": round(s, 2), "total_fps": round(sum(counts) / s), "fps_per_stream": round(sum(counts) / s / n, 1)}
        print(n, res[str(n)], flush=True)
    save("parallel_streams", {"clip": "testsrc2 1080p H.264, 500 frames, decoded with OpenCV in one thread per stream", "results": res})


def dnn_vs_ort():
    x = np.random.default_rng(0).random((1, 3, 640, 640), dtype=np.float32)
    res = {}
    for m in ("yolo11n.onnx", "yolo11s.onnx"):
        p = work / m
        if not p.exists():
            continue
        so = ort.SessionOptions(); so.intra_op_num_threads = 6
        s = ort.InferenceSession(str(p), so, providers=["CPUExecutionProvider"]); name = s.get_inputs()[0].name
        row = {"onnxruntime": med(lambda _: s.run(None, {name: x}), range(20))}
        try:
            net = cv2.dnn.readNetFromONNX(str(p)); cv2.setNumThreads(6)

            def fwd(_):
                net.setInput(x); return net.forward()
            row["opencv_dnn"] = med(fwd, range(20))
            a, b = s.run(None, {name: x})[0], fwd(0)
            row["max_abs_output_difference"] = float(np.abs(a - b).max())
        except Exception as e:
            row["opencv_dnn"] = {"error": str(e)[:300]}
        res[m] = row; print(m, row, flush=True)
    save("dnn_vs_ort", {"results": res})


def memory():
    code = r'''
import sys, json, psutil, gc
p = psutil.Process(); mb = lambda: round(p.memory_info().rss / 2**20)
r = {"python": mb()}
import numpy; r["numpy"] = mb()
import cv2; r["cv2"] = mb()
import onnxruntime as ort; r["onnxruntime"] = mb()
import torch; r["torch"] = mb()
import ultralytics; from ultralytics import YOLO; r["ultralytics"] = mb()
s = ort.InferenceSession(sys.argv[1], providers=["CPUExecutionProvider"]); r["session"] = mb()
x = numpy.zeros((1, 3, 640, 640), numpy.float32)
s.run(None, {s.get_inputs()[0].name: x}); r["after_first_run"] = mb()
print(json.dumps(r))
'''
    res = {}
    for m in ("yolo11n.onnx", "yolo11s.onnx"):
        o = subprocess.run([sys.executable, "-c", code, str(work / m)], capture_output=True, text=True)
        res[m] = json.loads(o.stdout.strip().splitlines()[-1]); print(m, res[m], flush=True)
    save("import_memory", {"note": "resident memory in MB after each step, in that order", "results": res})


only = sys.argv[4:]
for f in (jpeg_quality, resize_methods, drawing, parallel_streams, dnn_vs_ort, memory):
    if only and f.__name__ not in only:
        continue
    key = {"jpeg_quality": "image_formats", "drawing": "drawing_cost", "memory": "import_memory"}.get(f.__name__, f.__name__)
    LOAD[key] = wait_quiet(); t0 = time.time()
    try:
        f()
    except Exception as e:
        print("FAILED", f.__name__, repr(e), flush=True)
    print(f.__name__, "took", round(time.time() - t0), "s", flush=True)
print("ALL DONE", flush=True)
