"""Five small CPU experiments: frame sampling, frame skipping, cropping to a region, test-time augmentation,
and plain OpenCV methods against YOLO.
Usage: python week_suite4.py workdir outdir      (workdir holds yolo11n.pt, yolo11s.pt and yolo11n.onnx; ffmpeg on PATH)"""
import json, os, platform, statistics, subprocess, sys, time
from pathlib import Path
import cv2, numpy as np, onnxruntime as ort, torch, ultralytics
from ultralytics import YOLO

work, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
out.mkdir(parents=True, exist_ok=True)
os.chdir(work)
torch.set_num_threads(6)
ENV = {"ultralytics": ultralytics.__version__, "onnxruntime": ort.__version__, "torch": torch.__version__,
       "opencv": cv2.__version__, "platform": platform.platform(), "cpu": "Ryzen 5 4600H (6 cores / 12 threads)"}
ASSETS = Path(ultralytics.__file__).parent / "assets"


def save(name, data):
    (out / f"{name}.json").write_text(json.dumps({"env": ENV, **data}, indent=1)); print("saved", name, flush=True)


def med_ms(fn, warm=3, runs=15, repeats=3):
    meds = []
    for _ in range(repeats):
        for _ in range(warm):
            fn()
        t = []
        for _ in range(runs):
            a = time.perf_counter(); fn(); t.append((time.perf_counter() - a) * 1000)
        meds.append(statistics.median(t))
    return {"best_median_ms": round(min(meds), 2), "worst_median_ms": round(max(meds), 2)}


def make_clip(name, gop):
    if not Path(name).exists():
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=25:duration=60",
                        "-c:v", "libx264", "-b:v", "6M", "-g", str(gop), "-pix_fmt", "yuv420p", name], check=True)


def sampling():
    """Keep every Nth frame of a 60 s 1080p clip three ways, and check that seeking lands on the same pixels."""
    res = {}
    for gop in (25, 250):
        name = f"s4_gop{gop}.mp4"; make_clip(name, gop)
        ref, c = {}, cv2.VideoCapture(name)
        i = 0
        while True:
            ok, f = c.read()
            if not ok:
                break
            if i % 5 == 0:
                ref[i] = cv2.resize(f, (192, 108))
            i += 1
        total = i; c.release()
        for n in (5, 25, 125):
            want = list(range(0, total, n))
            row = {"kept": len(want)}
            for method in ("read_all", "grab_then_retrieve", "seek"):
                times = []
                for _ in range(3):
                    c = cv2.VideoCapture(name); got = 0; bad = 0; kept = []
                    a = time.perf_counter()
                    if method == "seek":
                        for k in want:
                            c.set(cv2.CAP_PROP_POS_FRAMES, k); ok, f = c.read()
                            if ok:
                                kept.append((k, f))
                    else:
                        for k in range(total):
                            if method == "read_all":
                                ok, f = c.read()
                                if ok and k % n == 0:
                                    kept.append((k, f))
                            else:
                                ok = c.grab()
                                if ok and k % n == 0:
                                    ok, f = c.retrieve(); kept.append((k, f))
                    times.append(time.perf_counter() - a)
                    c.release()
                    for k, f in kept:
                        if float(np.mean(cv2.absdiff(cv2.resize(f, (192, 108)), ref[k]))) > 2.0:
                            bad += 1
                    del kept
                row[method] = {"seconds_median": round(statistics.median(times), 2), "seconds_min": round(min(times), 2),
                               "frames_that_differ_from_sequential": bad}
            res[f"gop{gop}_every{n}"] = row; print(gop, n, row, flush=True)
    save("frame_sampling", {"clip": "ffmpeg testsrc2, 1920x1080, 25 fps, 60 s, H.264 6 Mbit/s; a test pattern, not camera footage",
                            "results": res})


def skipping():
    """A 720p clip read with grab(), with YOLO11n (ONNX Runtime) run on every Nth frame only."""
    if not Path("s4_720.mp4").exists():
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=25:duration=20",
                        "-c:v", "libx264", "-b:v", "3M", "-pix_fmt", "yuv420p", "s4_720.mp4"], check=True)
    m = YOLO("yolo11n.onnx", task="detect")
    warm = np.zeros((720, 1280, 3), np.uint8)
    for _ in range(3):
        m.predict(warm, imgsz=640, device="cpu", verbose=False)
    res = {}
    for n in (1, 2, 3, 5, 10):
        times = []
        for _ in range(3):
            c = cv2.VideoCapture("s4_720.mp4"); k = 0; runs = 0
            a = time.perf_counter()
            while c.grab():
                if k % n == 0:
                    ok, f = c.retrieve(); m.predict(f, imgsz=640, device="cpu", verbose=False); runs += 1
                k += 1
            times.append(time.perf_counter() - a); c.release()
        t = statistics.median(times)
        res[str(n)] = {"source_frames": k, "detector_runs": runs, "seconds": round(t, 2),
                       "source_fps": round(k / t, 1), "ms_per_source_frame": round(t / k * 1000, 1)}
        print(n, res[str(n)], flush=True)
    save("frame_skipping", {"model": "yolo11n onnx 640", "clip": "testsrc2 1280x720, 25 fps, 20 s", "results": res})


def canvas(scale, w=1920, h=1080, x=900, y=300):
    """bus.jpg shrunk and pasted onto a flat grey frame: a small-object scene with known content."""
    img = cv2.imread(str(ASSETS / "bus.jpg"))
    small = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    f = np.full((h, w, 3), 114, np.uint8)
    f[y:y + small.shape[0], x:x + small.shape[1]] = small
    return f, small.shape


def found(r):
    cls = r.boxes.cls.cpu().numpy().astype(int); conf = r.boxes.conf.cpu().numpy()
    return {"persons": int((cls == 0).sum()), "bus": int((cls == 5).sum()), "boxes": int(len(cls)),
            "mean_person_conf": round(float(conf[cls == 0].mean()), 3) if (cls == 0).any() else None}


def crop():
    m = YOLO("yolo11s.pt")
    res = {}
    for scale in (0.15, 0.25, 0.35, 0.5):
        f, shp = canvas(scale)
        x0, y0 = 900 + shp[1] // 2 - 320, 300 + shp[0] // 2 - 320
        x0 = max(0, min(x0, 1920 - 640)); y0 = max(0, min(y0, 1080 - 640))
        roi = f[y0:y0 + 640, x0:x0 + 640]
        row = {"pasted_height_px": shp[0]}
        for label, im, size in (("full_frame_640", f, 640), ("roi640_at_640", roi, 640),
                                ("roi640_at_480", roi, 480), ("roi640_at_320", roi, 320)):
            fn = lambda: m.predict(im, imgsz=size, conf=0.25, device="cpu", verbose=False)
            row[label] = {**med_ms(fn, runs=10), **found(fn()[0])}
        res[str(scale)] = row; print(scale, row, flush=True)
    save("crop_roi", {"model": "yolo11s PyTorch", "frame": "1920x1080 grey canvas with bus.jpg pasted at the given scale; "
                      "one photograph, illustration only", "results": res})


def tta():
    res = {}
    for w in ("yolo11n.pt", "yolo11s.pt"):
        m = YOLO(w)
        for name, im in (("bus", cv2.imread(str(ASSETS / "bus.jpg"))), ("zidane", cv2.imread(str(ASSETS / "zidane.jpg"))),
                         ("bus_small", canvas(0.2)[0])):
            row = {}
            for aug in (False, True):
                fn = lambda: m.predict(im, imgsz=640, conf=0.25, augment=aug, device="cpu", verbose=False)
                row["augment" if aug else "plain"] = {**med_ms(fn, runs=10), **found(fn()[0])}
            res[f"{w[:-3]}_{name}"] = row; print(w, name, row, flush=True)
    save("tta", {"imgsz": 640, "conf": 0.25, "results": res})


def opencv_vs_yolo():
    # Haar cascades and HOG are not in the main OpenCV 5 package, so only the methods that ship with it are timed
    res_has = {"HOGDescriptor": hasattr(cv2, "HOGDescriptor"), "CascadeClassifier": hasattr(cv2, "CascadeClassifier")}
    base, _ = canvas(0.45, 1280, 720, 400, 60)
    frames = [np.roll(base, k * 6, axis=1) for k in range(20)]
    idx = [0]

    def nxt():
        idx[0] = (idx[0] + 1) % len(frames); return frames[idx[0]]

    prev = [cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY)]

    def diff():
        g = cv2.cvtColor(nxt(), cv2.COLOR_BGR2GRAY)
        d = cv2.threshold(cv2.absdiff(g, prev[0]), 25, 255, cv2.THRESH_BINARY)[1]
        cv2.findContours(d, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); prev[0] = g

    mog = cv2.createBackgroundSubtractorMOG2()

    def mog2():
        d = mog.apply(nxt()); cv2.findContours(d, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    m = YOLO("yolo11n.onnx", task="detect")
    res = {}
    res["frame_difference"] = med_ms(diff)
    res["mog2_background_subtraction"] = med_ms(mog2)
    res["yolo11n_onnx_640"] = med_ms(lambda: m.predict(nxt(), imgsz=640, device="cpu", verbose=False), runs=10)
    res["yolo_on_frame0"] = found(m.predict(frames[0], imgsz=640, device="cpu", verbose=False)[0])
    for k, v in res.items():
        print(k, v, flush=True)
    save("opencv_vs_yolo", {"frame": "1280x720 grey canvas with bus.jpg pasted at 0.45, shifted 6 px per frame", "in_main_package": res_has, "results": res})


only = sys.argv[3:]
for f in (sampling, skipping, crop, tta, opencv_vs_yolo):
    if only and f.__name__ not in only:
        continue
    t0 = time.time()
    try:
        f()
    except Exception as e:
        print("FAILED", f.__name__, repr(e), flush=True)
    print(f.__name__, "took", round(time.time() - t0), "s", flush=True)
print("ALL DONE", flush=True)
