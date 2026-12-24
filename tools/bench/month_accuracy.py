"""Detection accuracy under different settings, scored with pycocotools. One JSON per configuration, so it can resume.
Usage: python month_accuracy.py weights_dir coco_dir outdir [dataset]
  coco_dir holds val2017/ and annotations/instances_val2017.json.  dataset is "coco" (default) or "ppe"."""
import contextlib, io, json, sys, time
from pathlib import Path
import cv2, numpy as np, torch, ultralytics
from pycocotools import mask as maskUtils
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval
from ultralytics import YOLO
from ultralytics.data.converter import coco80_to_coco91_class

WORK, DATA, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
SET = sys.argv[4] if len(sys.argv) > 4 else "coco"
OUT.mkdir(parents=True, exist_ok=True)


def load_coco():
    with contextlib.redirect_stdout(io.StringIO()):
        gt = COCO(str(DATA / "annotations" / "instances_val2017.json"))
    ids = sorted(gt.getImgIds())
    paths = [DATA / "val2017" / gt.imgs[i]["file_name"] for i in ids]
    cats = coco80_to_coco91_class()
    return gt, ids, paths, cats


def load_ppe():
    """YOLO label files from the valid and test splits turned into a COCO ground truth."""
    root = DATA
    names = ["helmet", "no-helmet", "no-vest", "person", "vest"]
    imgs, anns, paths, ids = [], [], [], []
    for split in ("valid", "test"):
        for p in sorted((root / split / "images").iterdir()):
            h, w = cv2.imread(str(p)).shape[:2]
            i = len(ids) + 1
            ids.append(i); paths.append(p); imgs.append({"id": i, "width": w, "height": h, "file_name": p.name})
            lab = root / split / "labels" / (p.stem + ".txt")
            for line in lab.read_text().splitlines() if lab.exists() else []:
                v = line.split()
                c, xy = int(v[0]), np.array(v[1:], float)
                if len(xy) == 4:
                    cx, cy, bw, bh = xy
                    x0, y0 = cx - bw / 2, cy - bh / 2
                else:
                    pts = xy.reshape(-1, 2)
                    x0, y0 = pts.min(0); bw, bh = pts.max(0) - pts.min(0)
                box = [x0 * w, y0 * h, bw * w, bh * h]
                anns.append({"id": len(anns) + 1, "image_id": i, "category_id": c + 1, "bbox": box, "area": box[2] * box[3], "iscrowd": 0})
    gt = COCO()
    gt.dataset = {"images": imgs, "annotations": anns, "categories": [{"id": k + 1, "name": n} for k, n in enumerate(names)]}
    with contextlib.redirect_stdout(io.StringIO()):
        gt.createIndex()
    return gt, ids, paths, [1, 2, 3, 4, 5]


GT, IDS, PATHS, CATS = load_coco() if SET == "coco" else load_ppe()
MODELS = {}


def model(name, task=None):
    if name not in MODELS:
        p = WORK / name
        MODELS[name] = YOLO(str(p), task="detect")
    return MODELS[name]


def rows_from(result, image_id, boxes=None):
    b = result.boxes
    xyxy = b.xyxy.cpu().numpy() if boxes is None else boxes
    return [{"image_id": image_id, "category_id": CATS[int(c)], "score": float(s),
             "bbox": [float(x0), float(y0), float(x1 - x0), float(y1 - y0)]}
            for (x0, y0, x1, y1), c, s in zip(xyxy, b.cls.cpu().numpy(), b.conf.cpu().numpy())]


def score(dets, ids):
    with contextlib.redirect_stdout(io.StringIO()):
        dt = GT.loadRes(dets)
        e = COCOeval(GT, dt, "bbox"); e.params.imgIds = ids; e.evaluate(); e.accumulate(); e.summarize()
    keys = ["AP", "AP50", "AP75", "AP_small", "AP_medium", "AP_large", "AR1", "AR10", "AR100", "AR_small", "AR_medium", "AR_large"]
    res = {k: round(float(v), 4) for k, v in zip(keys, e.stats)}
    per = {}
    for k, cat in enumerate(e.params.catIds):
        p = e.eval["precision"][:, :, k, 0, 2]
        p50 = p[0]
        if (p > -1).any():
            per[GT.cats[cat]["name"]] = {"AP": round(float(p[p > -1].mean()), 4), "AP50": round(float(p50[p50 > -1].mean()), 4)}
    res["per_class"] = per
    return res


def pr_at_thresholds(dets, thresholds):
    """Precision, recall and F1 at IoU 0.5 over the whole set for several confidence thresholds, crowd boxes ignored."""
    by = {}
    for d in dets:
        by.setdefault((d["image_id"], d["category_id"]), []).append(d)
    gts = {}
    for a in GT.dataset["annotations"]:
        gts.setdefault((a["image_id"], a["category_id"]), []).append(a)
    flags = []  # (score, is_true_positive, category)
    npos = {}
    for key, g in gts.items():
        npos[key[1]] = npos.get(key[1], 0) + sum(1 for a in g if not a.get("iscrowd"))
    for key, d in by.items():
        d.sort(key=lambda x: -x["score"])
        g = sorted(gts.get(key, []), key=lambda a: a.get("iscrowd", 0))
        ious = maskUtils.iou([x["bbox"] for x in d], [a["bbox"] for a in g], [a.get("iscrowd", 0) for a in g]) if g else None
        used = set()
        for i, x in enumerate(d):
            best, bj = 0.5, None
            for j, a in enumerate(g):
                if j in used and not a.get("iscrowd"):
                    continue
                if bj is not None and not g[bj].get("iscrowd") and a.get("iscrowd"):
                    break
                if ious[i][j] >= best:
                    best, bj = ious[i][j], j
            if bj is None:
                flags.append((x["score"], 0, key[1]))
            elif not g[bj].get("iscrowd"):
                used.add(bj); flags.append((x["score"], 1, key[1]))
    out = {}
    person = next(k for k, v in GT.cats.items() if v["name"] == "person")
    for t in thresholds:
        row = {}
        for label, keep, total in (("all", lambda c: True, sum(npos.values())), ("person", lambda c: c == person, npos.get(person, 0))):
            tp = sum(f for s, f, c in flags if s >= t and keep(c))
            n = sum(1 for s, f, c in flags if s >= t and keep(c))
            p, r = tp / n if n else 0, tp / total if total else 0
            row[label] = {"precision": round(p, 4), "recall": round(r, 4), "f1": round(2 * p * r / (p + r), 4) if p + r else 0,
                          "boxes": n, "false": n - tp}
        out[str(t)] = row
    return out


def run(name, weights="yolo11s.pt", transform=None, untransform=None, extra=None, predict=None, **kw):
    f = OUT / f"{SET}_{name}.json"
    if f.exists():
        return
    args = dict(conf=0.001, iou=0.7, max_det=300, verbose=False, device=0, imgsz=640)
    args.update(kw)
    m = model(weights)
    # model and input-size runs use every image; everything else uses every 5th image of val2017 (its baseline is "sub_base")
    every = 1 if SET != "coco" or name.startswith(("model_", "size_")) else 5
    ids = IDS[::every]
    dets, ms, t0 = [], [], time.time()
    for i, p in zip(ids, PATHS[::every]):
        im = cv2.imread(str(p))
        h, w = im.shape[:2]
        x = transform(im) if transform else im
        if predict:
            dets += predict(m, x, i, args)
            continue
        r = m.predict(x, **args)[0]
        ms.append(sum(r.speed.values()))
        boxes = untransform(r.boxes.xyxy.cpu().numpy(), w, h) if untransform else None
        dets += rows_from(r, i, boxes)
    res = {"dataset": SET, "images": len(ids), "weights": weights, "args": {k: v for k, v in args.items() if k != "verbose"},
           "ultralytics": ultralytics.__version__, "torch": torch.__version__,
           "median_ms_reported": round(float(np.median(ms)), 2) if ms else None, "wall_seconds": round(time.time() - t0),
           "detections": len(dets), **score(dets, ids)}
    if extra:
        res.update(extra(dets))
    f.write_text(json.dumps(res, indent=1))
    print(name, "AP", res["AP"], "AP50", res["AP50"], "small", res["AP_small"], round(time.time() - t0), "s", flush=True)


THRESH = [0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7, 0.8]
pr = lambda d: {"thresholds": pr_at_thresholds(d, THRESH)}


def jpeg(q):
    return lambda im: cv2.imdecode(cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, q])[1], 1)


def blur(s):
    return lambda im: cv2.GaussianBlur(im, (0, 0), s)


def motion(k):
    kern = np.zeros((k, k), np.float32); kern[k // 2, :] = 1 / k
    return lambda im: cv2.filter2D(im, -1, kern)


def dark(f):
    return lambda im: cv2.convertScaleAbs(im, alpha=f, beta=0)


def bright(beta):
    return lambda im: cv2.convertScaleAbs(im, alpha=1.0, beta=beta)


def noise(s):
    rng = np.random.default_rng(0)
    return lambda im: np.clip(im + rng.normal(0, s, im.shape), 0, 255).astype(np.uint8)


def lowres(f):
    return lambda im: cv2.resize(cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_AREA), (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LINEAR)


def gray(im):
    return cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)


def interp(flag):
    def f(im):
        s = 640 / max(im.shape[:2])
        return cv2.resize(im, (round(im.shape[1] * s), round(im.shape[0] * s)), interpolation=flag)

    def back(b, w, h):
        s = 640 / max(h, w)
        return b * np.array([w / round(w * s), h / round(h * s)] * 2)
    return f, back


def stretch_back(b, w, h):
    return b * np.array([w / 640, h / 640] * 2)


ROT = {"90": cv2.ROTATE_90_CLOCKWISE, "180": cv2.ROTATE_180}


def unrot90(b, w, h):
    # rotated clockwise: a point (x, y) moved to (h - y, x)
    return np.stack([b[:, 1], h - b[:, 2], b[:, 3], h - b[:, 0]], 1)


def unrot180(b, w, h):
    return np.stack([w - b[:, 2], h - b[:, 3], w - b[:, 0], h - b[:, 1]], 1)


def tiled(grid, overlap=0.2, with_full=True):
    """Predict on grid x grid overlapping tiles (plus the whole image), then class-wise NMS on the union."""
    from torchvision.ops import batched_nms

    def f(m, im, image_id, args):
        h, w = im.shape[:2]
        tw, th = int(w / (grid - (grid - 1) * overlap)), int(h / (grid - (grid - 1) * overlap))
        crops = [(0, 0, im)] if with_full else []
        for r in range(grid):
            for c in range(grid):
                x = min(int(c * tw * (1 - overlap)), w - tw); y = min(int(r * th * (1 - overlap)), h - th)
                x = w - tw if c == grid - 1 else x; y = h - th if r == grid - 1 else y
                crops.append((x, y, im[y:y + th, x:x + tw]))
        B, S, C = [], [], []
        for x, y, crop in crops:
            r = m.predict(crop, **args)[0].boxes
            B.append(r.xyxy.cpu() + torch.tensor([x, y, x, y])); S.append(r.conf.cpu()); C.append(r.cls.cpu())
        B, S, C = torch.cat(B), torch.cat(S), torch.cat(C)
        keep = batched_nms(B, S, C, 0.6)[:300]
        return [{"image_id": image_id, "category_id": CATS[int(C[k])], "score": float(S[k]),
                 "bbox": [float(B[k, 0]), float(B[k, 1]), float(B[k, 2] - B[k, 0]), float(B[k, 3] - B[k, 1])]} for k in keep]
    return f


def safe(*a, **k):
    try:
        run(*a, **k)
    except Exception as e:
        print("FAILED", a[0] if a else k, repr(e), flush=True)


if SET == "coco":
    for m in "ns":
        safe(f"sub_base_{m}", f"yolo11{m}.pt")
    safe("sub_base_s_square", rect=False)
    # model size
    for m in "nsml":
        safe(f"model_{m}", f"yolo11{m}.pt", extra=pr)
    # input size
    for m in "ns":
        for s in (320, 416, 512, 640, 768, 896, 1024, 1280):
            safe(f"size_{m}_{s}", f"yolo11{m}.pt", imgsz=s)
    # image damage, small and nano
    damage = {**{f"jpeg{q}": jpeg(q) for q in (90, 70, 50, 30, 20, 10, 5)},
              **{f"blur{s}": blur(s) for s in (1, 2, 3, 5)},
              **{f"motion{k}": motion(k) for k in (5, 9, 15, 25)},
              **{f"dark{int(f * 100)}": dark(f) for f in (0.6, 0.4, 0.25, 0.15, 0.08)},
              **{f"bright{b}": bright(b) for b in (60, 120)},
              **{f"noise{s}": noise(s) for s in (5, 10, 20, 40)},
              **{f"lowres{int(f * 100)}": lowres(f) for f in (0.75, 0.5, 0.35, 0.25)},
              "gray": gray}
    for key, fn in damage.items():
        safe(f"damage_s_{key}", transform=fn)
    for key, fn in damage.items():
        safe(f"damage_n_{key}", "yolo11n.pt", transform=fn)
    # NMS settings
    for t in (0.3, 0.45, 0.6, 0.8, 0.9):
        safe(f"nms_{t}", iou=t)
    safe("nms_agnostic", agnostic_nms=True)
    for k in (10, 30, 100):
        safe(f"maxdet_{k}", max_det=k)
    # precision and shape
    safe("half", half=True)
    safe("square", rect=False)
    safe("tta_s", augment=True)
    safe("tta_n", "yolo11n.pt", augment=True)
    safe("stretch", transform=lambda im: cv2.resize(im, (640, 640)), untransform=stretch_back)
    for key, flag in (("nearest", cv2.INTER_NEAREST), ("linear", cv2.INTER_LINEAR), ("area", cv2.INTER_AREA), ("cubic", cv2.INTER_CUBIC), ("lanczos", cv2.INTER_LANCZOS4)):
        f, back = interp(flag)
        safe(f"interp_{key}", transform=f, untransform=back)
    safe("swap_rgb", transform=lambda im: im[:, :, ::-1].copy())
    safe("rot90", transform=lambda im: cv2.rotate(im, ROT["90"]), untransform=unrot90)
    safe("rot180", transform=lambda im: cv2.rotate(im, ROT["180"]), untransform=unrot180)
    safe("flip", transform=lambda im: im[:, ::-1].copy(), untransform=lambda b, w, h: np.stack([w - b[:, 2], b[:, 1], w - b[:, 0], b[:, 3]], 1))
    # tiling
    safe("tile2_full", predict=tiled(2))
    safe("tile2_only", predict=tiled(2, with_full=False))
    safe("tile3_full", predict=tiled(3))
    safe("tile2_full_n", "yolo11n.pt", predict=tiled(2))
    # exported models on the CPU (square 640 input, so compare with "square" above)
    safe("onnx_s", "yolo11s.onnx", device="cpu")
    safe("int8_s", "yolo11s_int8.onnx", device="cpu")
else:
    safe("base", "ppe-yolo11s.pt", extra=pr)
    for s in (320, 416, 512, 640, 768, 960, 1280):
        safe(f"size_{s}", "ppe-yolo11s.pt", imgsz=s)
    for key, fn in {**{f"jpeg{q}": jpeg(q) for q in (50, 20, 10)}, **{f"blur{s}": blur(s) for s in (1, 2, 3)},
                    **{f"dark{int(f * 100)}": dark(f) for f in (0.4, 0.15, 0.08)}, **{f"noise{s}": noise(s) for s in (10, 20, 40)},
                    **{f"lowres{int(f * 100)}": lowres(f) for f in (0.5, 0.35, 0.25)}, "gray": gray}.items():
        safe(f"damage_{key}", "ppe-yolo11s.pt", transform=fn)
    safe("tile2_full", "ppe-yolo11s.pt", predict=tiled(2))
    safe("tta", "ppe-yolo11s.pt", augment=True)
print("ALL DONE", SET, flush=True)
