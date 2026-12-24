"""GPU timings on a laptop RTX 3050 (4 GB). Every experiment writes its own JSON as soon as it finishes.
Usage: python month_gpu.py weights_dir outdir [names...]     (weights_dir holds yolo11n/s/m/l.pt)"""
import json, os, platform, statistics, subprocess, sys, threading, time
from pathlib import Path
import cv2, numpy as np, psutil, torch, ultralytics
from ultralytics import YOLO

work, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
out.mkdir(parents=True, exist_ok=True)
IMG = cv2.imread(str(Path(ultralytics.__file__).parent / "assets" / "bus.jpg"))
MODELS = ["yolo11n", "yolo11s", "yolo11m", "yolo11l"]


def smi(q):
    r = subprocess.run(["nvidia-smi", f"--query-gpu={q}", "--format=csv,noheader,nounits"], capture_output=True, text=True)
    return [x.strip() for x in r.stdout.strip().split(",")]


def save(name, data):
    env = {"gpu": torch.cuda.get_device_name(0), "driver": smi("driver_version")[0], "torch": torch.__version__,
           "cuda": torch.version.cuda, "ultralytics": ultralytics.__version__, "platform": platform.platform(),
           "cpu": "Ryzen 5 4600H", "cpu_busy_percent_at_save": psutil.cpu_percent(1)}
    (out / f"{name}.json").write_text(json.dumps({"env": env, **data}, indent=1)); print("saved", name, flush=True)


def timed(fn, warm=20, runs=100, repeats=3):
    meds = []
    for _ in range(repeats):
        for _ in range(warm):
            fn()
        torch.cuda.synchronize()
        t = []
        for _ in range(runs):
            a = time.perf_counter(); fn(); torch.cuda.synchronize(); t.append((time.perf_counter() - a) * 1000)
        meds.append(statistics.median(t))
    return {"best_median_ms": round(min(meds), 2), "worst_median_ms": round(max(meds), 2)}


def net_of(name, half):
    n = YOLO(str(work / f"{name}.pt")).model.fuse().eval().cuda()
    return n.half() if half else n.float()


def forward(name, size=640, batch=1, half=False, **kw):
    n = net_of(name, half)
    x = torch.rand(batch, 3, size, size, device="cuda")
    x = x.half() if half else x
    with torch.inference_mode():
        r = timed(lambda: n(x), **kw)
        torch.cuda.reset_peak_memory_stats(); n(x); torch.cuda.synchronize()
        r["peak_tensor_mb"] = round(torch.cuda.max_memory_allocated() / 2**20)
    del n, x; torch.cuda.empty_cache()
    return r


def gpu_models():
    res = {}
    for m in MODELS:
        res[m] = {"fp32": forward(m), "fp16": forward(m, half=True)}; print(m, res[m], flush=True)
    save("gpu_models", {"input": 640, "batch": 1, "note": "model forward only, no preprocessing or NMS", "results": res})


def gpu_batch():
    res = {}
    for m in ("yolo11n", "yolo11s", "yolo11m"):
        for half in (False, True):
            for b in (1, 2, 4, 8, 16, 32):
                k = f"{m}_{'fp16' if half else 'fp32'}_b{b}"
                try:
                    r = forward(m, batch=b, half=half, warm=5, runs=30)
                    r["images_per_second"] = round(b * 1000 / r["best_median_ms"], 1)
                except torch.cuda.OutOfMemoryError:
                    r = {"error": "out of memory"}; torch.cuda.empty_cache()
                res[k] = r; print(k, r, flush=True)
    save("gpu_batch", {"input": 640, "results": res})


def gpu_sizes():
    res = {}
    for m in ("yolo11n", "yolo11s"):
        for s in (320, 480, 640, 800, 960, 1280):
            res[f"{m}_{s}"] = {"fp32": forward(m, size=s), "fp16": forward(m, size=s, half=True)}
            print(m, s, res[f"{m}_{s}"], flush=True)
    save("gpu_sizes", {"results": res})


def gpu_end_to_end():
    """predict() on a real 810x1080 photograph: preprocessing, forward and NMS, as Ultralytics reports them."""
    res = {}
    for m in MODELS:
        for dev in (0, "cpu"):
            y = YOLO(str(work / f"{m}.pt"))
            for _ in range(10):
                y.predict(IMG, device=dev, verbose=False)
            sp, tot = {"preprocess": [], "inference": [], "postprocess": []}, []
            for _ in range(60 if dev == 0 else 15):
                a = time.perf_counter(); r = y.predict(IMG, device=dev, verbose=False)[0]; tot.append((time.perf_counter() - a) * 1000)
                for k in sp:
                    sp[k].append(r.speed[k])
            k = f"{m}_{'gpu' if dev == 0 else 'cpu'}"
            res[k] = {**{f"{p}_ms": round(statistics.median(v), 2) for p, v in sp.items()},
                      "total_ms": round(statistics.median(tot), 2), "cpu_busy_percent": psutil.cpu_percent(0.5)}
            print(k, res[k], flush=True)
    save("gpu_end_to_end", {"image": "bus.jpg", "imgsz": 640, "results": res})


def gpu_first_run():
    code = r'''
import sys, time, json
t0 = time.perf_counter()
import numpy as np, torch
from ultralytics import YOLO
t1 = time.perf_counter()
m = YOLO(sys.argv[1]); t2 = time.perf_counter()
im = np.zeros((720, 1280, 3), np.uint8)
ms = []
for i in range(6):
    a = time.perf_counter(); m.predict(im, device=int(sys.argv[2]) if sys.argv[2] != "cpu" else "cpu", verbose=False); ms.append((time.perf_counter() - a) * 1000)
print(json.dumps({"import_s": round(t1 - t0, 2), "load_s": round(t2 - t1, 3), "first_ms": round(ms[0]), "second_ms": round(ms[1]), "sixth_ms": round(ms[5], 1)}))
'''
    res = {}
    for m in ("yolo11n", "yolo11s", "yolo11m"):
        for dev in ("0", "cpu"):
            reps = []
            for _ in range(5):
                o = subprocess.run([sys.executable, "-c", code, str(work / f"{m}.pt"), dev], capture_output=True, text=True)
                reps.append(json.loads(o.stdout.strip().splitlines()[-1]))
            k = f"{m}_{'gpu' if dev == '0' else 'cpu'}"
            res[k] = {f: statistics.median([r[f] for r in reps]) for f in reps[0]}; print(k, res[k], flush=True)
    save("gpu_first_run", {"note": "fresh process each time, median of 5", "results": res})


def gpu_sustained():
    """Four minutes of back-to-back YOLO11m forwards, sampling the card every 5 s."""
    n = net_of("yolo11m", False); x = torch.rand(4, 3, 640, 640, device="cuda")
    samples, lat, start = [], [], time.perf_counter()
    last = start
    with torch.inference_mode():
        while time.perf_counter() - start < 240:
            a = time.perf_counter(); n(x); torch.cuda.synchronize(); lat.append((time.perf_counter() - a) * 1000)
            if time.perf_counter() - last >= 5:
                last = time.perf_counter()
                temp, clk, power, util = smi("temperature.gpu,clocks.sm,power.draw,utilization.gpu")
                samples.append({"s": round(last - start), "median_ms": round(statistics.median(lat), 2), "temp_c": temp,
                                "sm_clock_mhz": clk, "power_w": power, "util": util})
                print(samples[-1], flush=True); lat = []
    save("gpu_sustained", {"model": "yolo11m fp32, batch 4, 640", "samples": samples})


def decode():
    """ffmpeg decode speed with and without the NVIDIA decoder, one stream and several at once."""
    clips = {}
    for codec, lib in (("h264", "libx264"), ("h265", "libx265")):
        for name, size in (("1080p", "1920x1080"), ("4k", "3840x2160")):
            f = work / f"month_{name}_{codec}.mp4"
            if not f.exists():
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"testsrc2=size={size}:rate=25:duration=20",
                                "-c:v", lib, "-b:v", "6M" if name == "1080p" else "20M", "-pix_fmt", "yuv420p", str(f)], check=True)
            clips[f"{name}_{codec}"] = f
    res = {}
    for k, f in clips.items():
        for mode, pre in (("cpu", []), ("nvdec", ["-hwaccel", "cuda"])):
            for streams in (1, 2, 4, 8):
                cmd = ["ffmpeg", "-loglevel", "error", *pre, "-i", str(f), "-f", "null", "-"]
                times, fails = [], 0
                for _ in range(3):
                    a = time.perf_counter()
                    ps = [subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE) for _ in range(streams)]
                    for p in ps:
                        p.communicate(); fails += p.returncode != 0
                    times.append(time.perf_counter() - a)
                t = statistics.median(times)
                res[f"{k}_{mode}_x{streams}"] = {"seconds": round(t, 2), "total_fps": round(500 * streams / t), "failed": fails}
                print(k, mode, streams, res[f"{k}_{mode}_x{streams}"], flush=True)
        save("decode_nvdec", {"clips": "ffmpeg testsrc2, 500 frames at 25 fps; not camera footage",
                              "ffmpeg": subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout.split("\n")[0],
                              "results": res})


def pipeline():
    """Decode a 1080p H.264 file with OpenCV and run predict on each frame: serial, then with a reader thread."""
    f = str(work / "month_1080p_h264.mp4")
    res = {}
    for m in ("yolo11n", "yolo11s", "yolo11m"):
        for dev in (0, "cpu"):
            y = YOLO(str(work / f"{m}.pt")); y.predict(IMG, device=dev, verbose=False)
            limit = 500 if dev == 0 else 150
            for mode in ("serial", "reader_thread"):
                c = cv2.VideoCapture(f); n = 0; a = time.perf_counter()
                if mode == "serial":
                    while n < limit:
                        ok, fr = c.read()
                        if not ok:
                            break
                        y.predict(fr, device=dev, verbose=False); n += 1
                else:
                    import queue
                    q = queue.Queue(8)

                    def rd():
                        for _ in range(limit):
                            ok, fr = c.read()
                            if not ok:
                                break
                            q.put(fr)
                        q.put(None)
                    threading.Thread(target=rd, daemon=True).start()
                    while (fr := q.get()) is not None:
                        y.predict(fr, device=dev, verbose=False); n += 1
                k = f"{m}_{'gpu' if dev == 0 else 'cpu'}_{mode}"
                res[k] = {"frames": n, "fps": round(n / (time.perf_counter() - a), 1), "cpu_busy_percent": psutil.cpu_percent(None)}
                print(k, res[k], flush=True); c.release()
    save("gpu_pipeline", {"clip": "testsrc2 1080p H.264", "results": res})


only = sys.argv[3:]
for f in (gpu_models, gpu_batch, gpu_sizes, gpu_end_to_end, gpu_first_run, gpu_sustained, decode, pipeline):
    if only and f.__name__ not in only:
        continue
    t0 = time.time()
    try:
        f()
    except Exception as e:
        print("FAILED", f.__name__, repr(e), flush=True)
    print(f.__name__, "took", round(time.time() - t0), "s", flush=True)
print("ALL DONE", flush=True)
