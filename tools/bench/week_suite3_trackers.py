"""Tracker cost and ID stability on SIMULATED detections (no detector involved).
Usage: python week_suite3_trackers.py outdir
N objects random-walk with slow drift across a 1280x720 frame for 300 frames; each frame every object is detected with
probability 0.9 (so 10 percent dropouts), box centres and sizes get gaussian jitter, plus 2 false boxes per frame.
Time is the tracker.update() call only. ID stability = number of distinct track ids that were ever reported / N true objects
(1.0 is perfect; above 1.0 means identities were split, which is what makes counts run high).
Simulated motion is not a real scene: use it for relative cost and as a stress test, not as an accuracy benchmark."""
import json, platform, statistics, sys, time
from pathlib import Path
from types import SimpleNamespace
import cv2, numpy as np, ultralytics
from ultralytics.trackers.byte_tracker import BYTETracker
from ultralytics.trackers.bot_sort import BOTSORT
from ultralytics.utils import YAML

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
cfgdir = Path(ultralytics.__file__).parent / "cfg" / "trackers"
IMG = cv2.resize(cv2.imread(str(Path(ultralytics.__file__).parent / "assets" / "bus.jpg")), (1280, 720))


class Det:
    def __init__(self, xywh, conf, cls):
        self.xywh, self.conf, self.cls = xywh, conf, cls
        self.xyxy = np.concatenate([xywh[:, :2] - xywh[:, 2:] / 2, xywh[:, :2] + xywh[:, 2:] / 2], 1) if len(xywh) else xywh

    def __len__(self):
        return len(self.conf)

    def __getitem__(self, i):
        return Det(self.xywh[i], self.conf[i], self.cls[i])


def args(kind, **over):
    d = YAML.load(cfgdir / ("bytetrack.yaml" if kind == "byte" else "botsort.yaml")); d.update(over)
    return SimpleNamespace(**d)


def make(kind, **over):
    a = args(kind, **over)
    return BYTETracker(a) if kind == "byte" else BOTSORT(a)


def frames(n_obj, n_frames=300, seed=1, dropout=0.1, n_false=2, vstd=1.5):
    rng = np.random.default_rng(seed)
    pos = rng.uniform([100, 100], [1180, 620], (n_obj, 2)); vel = rng.normal(0, vstd, (n_obj, 2))
    size = rng.uniform([30, 60], [70, 140], (n_obj, 2))
    for _ in range(n_frames):
        vel = 0.98 * vel + rng.normal(0, 0.1, vel.shape); pos += vel
        for k in range(2):
            lim = 1280 if k == 0 else 720
            bad = (pos[:, k] < 20) | (pos[:, k] > lim - 20); vel[bad, k] *= -1; pos[:, k] = np.clip(pos[:, k], 20, lim - 20)
        keep = rng.random(n_obj) > dropout
        xy = pos[keep] + rng.normal(0, 1.5, (keep.sum(), 2)); wh = size[keep] + rng.normal(0, 1.0, (keep.sum(), 2))
        conf = rng.uniform(0.35, 0.95, keep.sum())
        fxy = rng.uniform([0, 0], [1280, 720], (n_false, 2)); fwh = rng.uniform([30, 60], [70, 140], (n_false, 2)); fc = rng.uniform(0.25, 0.5, n_false)
        yield Det(
            np.concatenate([np.hstack([xy, wh]), np.hstack([fxy, fwh])]).astype(np.float32),
            np.concatenate([conf, fc]).astype(np.float32), np.zeros(keep.sum() + n_false, dtype=np.float32))


def run(kind, n_obj, n_false=2, vstd=1.5, **over):
    tr = make(kind, **over); times, ids = [], set(); n_frames = 300
    for i, det in enumerate(frames(n_obj, n_frames, n_false=n_false, vstd=vstd)):
        a = time.perf_counter(); r = tr.update(det, IMG); times.append((time.perf_counter() - a) * 1000)
        if i >= 10 and len(r):
            ids.update(int(v) for v in r[:, 4])
    times = times[10:]
    return {"median_ms": round(statistics.median(times), 3), "p95_ms": round(sorted(times)[int(.95 * len(times)) - 1], 3),
            "distinct_ids": len(ids), "id_ratio": round(len(ids) / n_obj, 2)}


res = {}
cfgs = [("bytetrack", "byte", {}), ("botsort_gmc_none", "bot", {"gmc_method": "none"}), ("botsort_gmc_sparseOptFlow_default", "bot", {})]
for name, kind, over in cfgs:
    res[name] = {}
    for n in [5, 20, 50, 100, 200]:
        r = [run(kind, n, **over) for _ in range(3)]
        best = min(r, key=lambda z: z["median_ms"])
        best["median_ms_worst_repeat"] = max(z["median_ms"] for z in r)
        res[name][str(n)] = best; print(name, n, best, flush=True)
res['no_false_boxes_id_ratio'] = {k: {str(n): run(kind, n, n_false=0, **over)['id_ratio'] for n in [5, 20, 50]} for k, kind, over in [('bytetrack', 'byte', {}), ('botsort_gmc_none', 'bot', {'gmc_method': 'none'})]}
print(res['no_false_boxes_id_ratio'], flush=True)
res['speed_stress_id_ratio_20_objects'] = {k: {str(v): run(kind, 20, n_false=0, vstd=v, **over)['id_ratio'] for v in [1.5, 4, 8, 12]} for k, kind, over in [('bytetrack', 'byte', {}), ('botsort_gmc_none', 'bot', {'gmc_method': 'none'})]}
print(res['speed_stress_id_ratio_20_objects'], flush=True)
(out / "trackers.json").write_text(json.dumps({"env": {"ultralytics": ultralytics.__version__, "platform": platform.platform(),
    "cpu": "Ryzen 5 4600H (6 cores / 12 threads)"}, "note": "simulated detections, tracker.update() only, 300 frames, 10% dropout, 2 false boxes per frame; defaults from the shipped yaml files",
    "results": res}, indent=1))
print("ALL DONE")
