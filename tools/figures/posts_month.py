"""Writes the COCO, GPU and CPU measured posts and their charts from tools/bench/results_month.
Run from tools/figures: PYTHONPATH=. python posts_month.py"""
import re
from pathlib import Path
from monthlib import bars, lines, load

POSTS = Path(__file__).resolve().parents[2] / "content" / "posts"
REPO = "https://github.com/mh-masum6875/vision-field-notes"
Y, V, E, T = "YOLO and Detection Basics", "Video Analytics", "Edge Hardware and Deployment", "Tools and Workflow"
A = lambda n: load(f"acc/coco_{n}")
f3 = lambda v: f"{v:.3f}"
MADE = []


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def post(date, slug, title, desc, cat, tags, intro, how, body, todo, limits, kind):
    assert len(title) <= 65, (slug, len(title))
    assert 80 <= len(desc) <= 170, (slug, len(desc))
    script = {"acc": "month_accuracy.py", "gpu": "month_gpu.py", "cpu": "month_cpu.py"}[kind]
    folder = "results_month/acc" if kind == "acc" else "results_month"
    run = (f"## Raw numbers\n\nThe script is [{script}]({REPO}/blob/main/tools/bench/{script}) and the JSON files it wrote are in the "
           f"[results folder]({REPO}/tree/main/tools/bench/{folder}), so you can check every figure here.")
    text = f"{intro}\n\n## How I measured it\n\n{how}\n\n{body}\n\n## What I would do\n\n{todo}\n\n## Limits\n\n{limits}\n\n{run}"
    (POSTS / f"{slug}.md").write_text(f'---\ntitle: "{title}"\ndescription: "{desc}"\ncategory: "{cat}"\ndate: {date}\ntags: [{tags}]\n---\n\n{text.strip()}\n',
                                      encoding="utf-8", newline="\n")
    MADE.append((date, slug, text))


def img(slug, alt, cap):
    return f'![{alt}](img:{slug}.png "{cap}")'


base, sq = A("sub_base_s"), A("sub_base_s_square")
basen = A("sub_base_n")
SUB = ("COCO val2017 is 5,000 everyday photographs with 80 labelled classes. For this test I used every fifth image, 1,000 in all, "
       "the standard YOLO11 weights, a 640 input and pycocotools for scoring. AP is the usual COCO average over IoU 0.5 to 0.95. "
       "AP50 only asks for 50% overlap.")
FULL = ("COCO val2017 is 5,000 everyday photographs with 80 labelled classes. I ran all of them with the standard Ultralytics weights "
        "and scored with pycocotools. AP is the usual COCO average over IoU 0.5 to 0.95. AP50 only asks for 50% overlap.")
LIM = ("COCO photos are not camera footage, and 1,000 of them is a sample. I would not read anything into a gap of a few thousandths. "
       "The numbers are for these weights and Ultralytics 8.4.214.")


def cls_table(pairs, a, b, la, lb, n=6):
    x, y = a["per_class"], b["per_class"]
    worst = sorted(x, key=lambda c: y[c]["AP"] - x[c]["AP"])[:n]
    return table(["Class", la, lb], [[c, f3(x[c]["AP"]), f3(y[c]["AP"])] for c in worst])


def damage(keys, labels):
    rows, s, n = [], [], []
    for k, lab in zip(keys, labels):
        ds = base if k is None else A(f"damage_s_{k}")
        dn = basen if k is None else A(f"damage_n_{k}")
        rows.append([lab, f3(ds["AP"]), f3(ds["AP50"]), f3(ds["AP_small"]), f3(dn["AP"])])
        s.append(ds["AP"]); n.append(dn["AP"])
    return table(["Images", "YOLO11s AP", "YOLO11s AP50", "YOLO11s small AP", "YOLO11n AP"], rows), s, n


s_ = lambda k: A(f"damage_s_{k}")

# 1 model size
M = {m: A(f"model_{m}") for m in "nsml"}
slug = "yolo11-n-s-m-l-coco-accuracy-compared"
bars(f"{slug}.png", list("nsml"), [("AP", [M[m]["AP"] for m in "nsml"]), ("AP on small objects", [M[m]["AP_small"] for m in "nsml"])],
     "Score (higher is better)", "YOLO11 sizes on COCO val2017", ylim=(0, 0.65))
post("2026-12-26", slug, "YOLO11 n vs s vs m vs l: Accuracy Measured on All of COCO val",
     f"I scored four YOLO11 sizes on all 5,000 COCO val images. AP goes {M['n']['AP']:.3f}, {M['s']['AP']:.3f}, {M['m']['AP']:.3f}, {M['l']['AP']:.3f}. The last step buys very little.",
     Y, "yolo11, accuracy, coco, model-size",
     "Choosing a model size is a trade of accuracy against time. Time is the easy half to find. This is the accuracy side, measured instead of copied from a table.",
     FULL,
     table(["Model", "AP", "AP50", "AP small", "AP medium", "AP large"], [[f"YOLO11{m}"] + [f3(M[m][k]) for k in ("AP", "AP50", "AP_small", "AP_medium", "AP_large")] for m in "nsml"])
     + "\n\n" + img(slug, "Bar chart of AP and small object AP rising from YOLO11n to YOLO11l, with a small gain from m to l", "All 5,000 images, input 640.")
     + f"\n\nGoing from n to s adds {M['s']['AP'] - M['n']['AP']:.3f} AP. From s to m adds {M['m']['AP'] - M['s']['AP']:.3f}. From m to l adds only {M['l']['AP'] - M['m']['AP']:.3f}. "
     f"Small objects are the weak point at every size: even the large model scores {M['l']['AP_small']:.3f} on them against {M['l']['AP_large']:.3f} on large ones.\n\n"
     "My figures land close to the ones Ultralytics publishes, which is a useful check that the scoring is set up correctly.",
     "Start with s. Move to m if the errors you see on your own footage justify the extra time, and test l only if m is close but not enough. "
     "For the wider trade-off see [choosing a YOLO model size](post:choosing-yolo-model-size). "
     "If small objects are the problem, a larger model helps less than you might hope; look at [how many pixels are on the target](post:how-many-pixels-on-target-camera-distance-and-lens) and [what mAP hides](post:what-map-hides).",
     "COCO photos are not camera footage. A model fine-tuned on your own classes can rank differently.", "acc")

# 2 GPU vs CPU end to end
G = load("gpu_end_to_end")["results"]
slug = "laptop-rtx-3050-vs-cpu-yolo11-speed"
ms = list("nsml")
bars(f"{slug}.png", [f"YOLO11{m}" for m in ms], [("RTX 3050 laptop", [G[f"yolo11{m}_gpu"]["total_ms"] for m in ms]), ("Ryzen 5 4600H", [G[f"yolo11{m}_cpu"]["total_ms"] for m in ms])],
     "Milliseconds per image (lower is better)", "Whole predict call, one 810x1080 photo", fmt="{:.0f}")
post("2026-12-26", slug, "RTX 3050 Laptop vs CPU for YOLO11: How Much Faster?",
     "Four YOLO11 sizes timed end to end on a laptop RTX 3050 and on its Ryzen 5 CPU. The gap grows from about 3 times to about 10 times with model size.",
     E, "gpu, rtx-3050, yolo11, latency",
     "My earlier timing posts used only the CPU of this laptop. It also has a small NVIDIA card, an RTX 3050 with 4 GB, so here is the same job on both.",
     "One photograph, `predict()` at 640 in PyTorch, after ten warm-up calls. The total covers preprocessing, the forward pass and NMS. It does not include decoding a video.",
     table(["Model", "GPU total (ms)", "CPU total (ms)", "Times faster", "GPU forward (ms)", "CPU forward (ms)"],
           [[f"YOLO11{m}", G[f"yolo11{m}_gpu"]["total_ms"], G[f"yolo11{m}_cpu"]["total_ms"], f"{G[f'yolo11{m}_cpu']['total_ms'] / G[f'yolo11{m}_gpu']['total_ms']:.1f}",
             G[f"yolo11{m}_gpu"]["inference_ms"], G[f"yolo11{m}_cpu"]["inference_ms"]] for m in ms])
     + "\n\n" + img(slug, "Bar chart comparing GPU and CPU time per image; the CPU bars grow steeply with model size", "Medians, RTX 3050 laptop GPU and Ryzen 5 4600H.")
     + f"\n\nOn the GPU the nano and small models take almost the same time. At one image at a time they are not using the card fully, and preprocessing plus NMS (about {G['yolo11n_gpu']['preprocess_ms'] + G['yolo11n_gpu']['postprocess_ms']:.1f} ms) is a visible share of the total.",
     "On a GPU like this there is little reason to pick nano over small for a single stream, since small is more accurate. On CPU only, size matters a lot. "
     "Before buying hardware, [measure FPS and latency correctly](post:measuring-fps-and-latency-correctly), check [how many frames per second the job needs](post:how-many-fps-does-analytics-need) and read [CPU inference with OpenVINO and ONNX Runtime](post:cpu-only-inference-openvino-onnx-runtime).",
     "One laptop, plugged in, single image. Exported formats such as TensorRT or ONNX would change both columns.", "gpu")

# 3 JPEG
q = [90, 70, 50, 30, 20, 10, 5]
slug = "jpeg-quality-effect-on-yolo-accuracy"
tb, sv, nv = damage([None] + [f"jpeg{x}" for x in q], ["original"] + [f"JPEG quality {x}" for x in q])
bars(f"{slug}.png", ["orig"] + [str(x) for x in q], [("YOLO11s", sv), ("YOLO11n", nv)], "AP", "Accuracy against JPEG quality", ylim=(0, 0.55))
post("2026-12-27", slug, "How Far Can You Compress JPEG Before YOLO Gets Worse?",
     f"Re-saving COCO images at lower JPEG quality: at 70 YOLO11s loses little, at 30 it drops to {s_('jpeg30')['AP']:.2f} AP and at 10 to {s_('jpeg10')['AP']:.2f}. Full table inside.",
     V, "jpeg, compression, yolo11, accuracy",
     "Sending stills instead of full quality frames saves bandwidth and disk. The question is where the detector starts to pay for it.",
     SUB + " Each image was re-encoded with OpenCV at the given quality before detection.", tb + "\n\n"
     + img(slug, "Bar chart showing AP holding up to JPEG quality 70 and collapsing below 30", "1,000 COCO images.")
     + f"\n\nThe curve has a knee. From the original to quality 70 the small model goes from {f3(base['AP'])} to {f3(s_('jpeg70')['AP'])}. At 30 it is {f3(s_('jpeg30')['AP'])}, and at 5 almost nothing is found. The nano model follows the same shape.",
     "I would store evidence images at quality 70 or higher and never feed a detector anything below 50 without testing it. "
     "Video codecs behave differently from single JPEGs, so check [preprocessing mismatches](post:preprocessing-mismatches-that-cost-accuracy). "
     "See also [measuring latency correctly](post:measuring-fps-and-latency-correctly) and [what mAP hides](post:what-map-hides).",
     LIM + " The originals are already JPEG files, so this is a second round of compression.", "acc")

# 4 input size
S = [320, 416, 512, 640, 768, 896, 1024, 1280]
Zs, Zn = [A(f"size_s_{x}") for x in S], [A(f"size_n_{x}") for x in S]
slug = "yolo-input-size-vs-accuracy-on-coco"
lines(f"{slug}.png", S, [("YOLO11s AP", [z["AP"] for z in Zs]), ("YOLO11s small", [z["AP_small"] for z in Zs]), ("YOLO11s large", [z["AP_large"] for z in Zs])],
      "Input size (pixels)", "AP", "YOLO11s accuracy by input size", ylim=(0, 0.75))
post("2027-01-01", slug, "Bigger imgsz Helps Small Objects and Hurts Large Ones",
     f"All of COCO val at eight input sizes. YOLO11s small object AP rises from {Zs[0]['AP_small']:.2f} to {Zs[-1]['AP_small']:.2f} while large object AP falls after 640.",
     Y, "imgsz, input-size, yolo11, small-objects",
     "Raising `imgsz` is the standard answer to missed small objects. It does help them. It also has a cost that the single AP number hides until you split it by object size.",
     FULL + " Only the `imgsz` argument changed.",
     table(["Input", "s AP", "s small", "s medium", "s large", "n AP", "n small"], [[x, f3(a["AP"]), f3(a["AP_small"]), f3(a["AP_medium"]), f3(a["AP_large"]), f3(b["AP"]), f3(b["AP_small"])] for x, a, b in zip(S, Zs, Zn)])
     + "\n\n" + img(slug, "Line chart: small object AP rises with input size while large object AP falls above 640", "All 5,000 images.")
     + f"\n\nOverall AP for the small model peaks at 768 ({f3(Zs[4]['AP'])}), barely above 640 ({f3(Zs[3]['AP'])}), and then falls. "
     f"Large object AP goes from {f3(Zs[3]['AP_large'])} at 640 to {f3(Zs[-1]['AP_large'])} at 1280. The likely reason is that large objects become bigger than anything the model saw in training, though I have not tested that separately.",
     "Pick the size from the objects you care about. If they are small in the frame, 768 to 1024 is worth a test. If they are large, 640 or below is better and faster. "
     "See [input resolution or model size](post:input-resolution-or-model-size), [latency by input size](post:yolo-input-size-cpu-latency-measured) and [pixels on target](post:how-many-pixels-on-target-camera-distance-and-lens).",
     "COCO has few very tiny objects compared with a wide-angle camera view. A model trained at a larger size would not show the same fall.", "acc")

# 5 NMS
t = [0.3, 0.45, 0.6, 0.7, 0.8, 0.9]
N = [base if x == 0.7 else A(f"nms_{x}") for x in t]
ag = A("nms_agnostic")
slug = "nms-iou-threshold-effect-on-accuracy"
lines(f"{slug}.png", t, [("AP", [x["AP"] for x in N]), ("AP50", [x["AP50"] for x in N])], "NMS IoU threshold", "Score", "YOLO11s on COCO: the NMS setting", ylim=(0.35, 0.7))
post("2027-01-03", slug, "Does the NMS IoU Threshold Matter? YOLO11s on COCO",
     "I swept the NMS IoU threshold from 0.3 to 0.9 and tried class-agnostic NMS. Accuracy moves only a little, except at the high end where duplicates pile up.",
     Y, "nms, iou, yolo11, accuracy",
     "Non-maximum suppression removes overlapping boxes for the same object. Its IoU threshold gets tuned a lot, so I checked how much there is to win.",
     SUB + " The `iou` argument was changed; 0.7 is the Ultralytics default.",
     table(["NMS IoU", "AP", "AP50", "AP75"], [[x, f3(n["AP"]), f3(n["AP50"]), f3(n["AP75"])] for x, n in zip(t, N)] + [["0.7, class agnostic", f3(ag["AP"]), f3(ag["AP50"]), f3(ag["AP75"])]])
     + "\n\n" + img(slug, "Line chart: AP and AP50 are nearly flat from 0.45 to 0.7 and dip at 0.9", "1,000 COCO images.")
     + f"\n\nBetween 0.45 and 0.8 AP stays within {max(n['AP'] for n in N[1:5]) - min(n['AP'] for n in N[1:5]):.3f}. AP50 is best at the lower settings and AP75 at 0.8, "
     "because a high threshold keeps more candidate boxes, some of them duplicates and some of them better fitted. Class agnostic NMS was slightly worse here, since COCO has real overlaps between classes, such as a person on a bicycle.",
     "Leave it at the default unless you can see duplicate boxes or merged neighbours on your own footage. For crowded scenes test a higher value, for duplicate counts a lower one. "
     "[IoU and NMS explained](post:iou-and-nms-explained) has the basics, [confidence threshold tuning](post:confidence-threshold-tuning) matters far more, and [NMS time cost](post:yolo-confidence-threshold-nms-cost) covers speed.",
     LIM + " AP is computed with a very low confidence threshold, which is not how you would run it live.", "acc")

# 6 first inference
F = load("gpu_first_run")["results"]
keys = [f"yolo11{m}_{d}" for m in "nsm" for d in ("gpu", "cpu")]
slug = "yolo-first-inference-is-slow-warmup"
labs = [k.replace("yolo11", "").replace("_", " ") for k in keys]
bars(f"{slug}.png", labs, [("first call", [F[k]["first_ms"] for k in keys])], "Milliseconds", "First predict() call in a fresh process", fmt="{:.0f}")
post("2027-01-05", slug, "Why the First YOLO Inference Takes Seconds",
     "In a fresh Python process the first YOLO11 predict call took 2.5 to 3 seconds, on GPU and CPU alike. Warm up before you accept real frames.",
     E, "latency, warmup, cold-start, yolo11",
     "A health check times out, or the first camera frame after a restart is missed. Both can come from the same thing: the first call is nothing like the later ones.",
     "Each run started a new Python process, imported the libraries, loaded the weights and called `predict()` six times on a blank 720p frame. The table shows the median of five processes.",
     table(["Model and device", "Imports (s)", "Weights load (s)", "First call (ms)", "Second (ms)", "Sixth (ms)"],
           [[l, F[k]["import_s"], F[k]["load_s"], F[k]["first_ms"], F[k]["second_ms"], F[k]["sixth_ms"]] for l, k in zip(labs, keys)])
     + "\n\n" + img(slug, "Bar chart of first call times between 2.5 and 3 seconds for every model and device", "Median of five fresh processes.")
     + "\n\nThe weights load in under a tenth of a second. Importing the libraries takes about 3.3 seconds, and the first call another 2.5 to 3. The model size barely matters, so this is setup work, not arithmetic.",
     "Run a dummy frame at the real input size when the service starts, and only then report ready. Allow for six seconds or more after a restart in watchdog settings. "
     "See [watchdogs for unattended boxes](post:watchdogs-for-unattended-edge-boxes), [updating models on edge devices](post:updating-models-on-edge-devices) and [profiling a Python vision pipeline](post:profiling-a-python-vision-pipeline).",
     "One laptop with an SSD. A small board with an SD card will be slower to import. I did not measure which part of the first call costs most.", "gpu")

# 7 noise
ns = [5, 10, 20, 40]
slug = "image-noise-effect-on-yolo-accuracy"
tb, sv, nv = damage([None] + [f"noise{x}" for x in ns], ["original"] + [f"noise sigma {x}" for x in ns])
bars(f"{slug}.png", ["0"] + [str(x) for x in ns], [("YOLO11s", sv), ("YOLO11n", nv)], "AP", "Accuracy against added noise", ylim=(0, 0.55))
post("2027-01-07", slug, "How Much Does Sensor Noise Hurt YOLO?",
     f"Gaussian noise added to COCO images: sigma 10 costs little, sigma 40 halves YOLO11s AP from {base['AP']:.2f} to {s_('noise40')['AP']:.2f}. Both model sizes tested.",
     V, "noise, night, yolo11, robustness",
     "Cameras raise the gain when light is poor, and gain means noise. I added it in controlled amounts to see when it starts to matter.",
     SUB + " Noise was Gaussian, added to pixel values on a 0 to 255 scale with a fixed random seed.",
     tb + "\n\n" + img(slug, "Bar chart of AP falling as noise increases, sharply at sigma 40", "1,000 COCO images.")
     + f"\n\nSigma 5 and 10 are close to harmless ({f3(s_('noise5')['AP'])} and {f3(s_('noise10')['AP'])}). The fall steepens after 20. "
     f"The nano model loses a bigger share: it ends at {f3(A('damage_n_noise40')['AP'])} from {f3(basen['AP'])}.",
     "Fix the light or the exposure before reaching for a bigger model. A slower shutter trades noise for blur, so test both on real footage. "
     "Read [exposure, shutter and gain](post:exposure-shutter-speed-and-gain-for-detection), [a night and bad weather test set](post:night-and-bad-weather-test-set) and [day and night switching](post:day-night-switching-ir-cut-filter).",
     LIM + " Real sensor noise is not exactly Gaussian, and camera noise reduction smears detail in its own way.", "acc")

# 8 sustained
H = load("gpu_sustained")["samples"]
xs = [h["s"] for h in H]
slug = "laptop-gpu-thermal-throttling-yolo"
lines(f"{slug}.png", xs, [("median ms per batch", [h["median_ms"] for h in H]), ("temperature C", [float(h["temp_c"]) for h in H]), ("power W", [float(h["power_w"]) for h in H])],
      "Seconds of continuous load", "Value", "RTX 3050 laptop under four minutes of YOLO11m")
pick = [h for i, h in enumerate(H) if i in (0, 5, 11, 23, 35, len(H) - 1)]
post("2027-01-07", slug, "A Laptop GPU Is 20% Slower After One Minute of YOLO",
     f"Four minutes of continuous YOLO11m on an RTX 3050 laptop. Batch time rose from {H[0]['median_ms']:.0f} to {max(h['median_ms'] for h in H):.0f} ms as power draw fell from about 74 to 45 watts.",
     E, "thermal, gpu, benchmark, edge",
     "A short benchmark shows a laptop or a small box at its best. A camera system runs all day. I kept the card busy for four minutes and sampled it every five seconds.",
     "YOLO11m forward passes back to back, batch of 4 at 640, FP32. Temperature, clock and power came from `nvidia-smi`.",
     table(["Seconds", "Median batch (ms)", "Temperature (C)", "Core clock (MHz)", "Power (W)"], [[h["s"], h["median_ms"], h["temp_c"], h["sm_clock_mhz"], h["power_w"]] for h in pick])
     + "\n\n" + img(slug, "Line chart of batch time rising in the first minute then holding flat while power settles near 45 watts", "Sampled every 5 seconds.")
     + "\n\nThe fast numbers only last about the first minute. After that the batch time stays near 112 ms. The temperature sits in the mid to high 80s and the power draw settles far below where it started. "
     "I read that as the laptop limiting power to control heat, but I did not log the throttle reason flags, so treat the cause as a likely one.",
     "Size hardware from the steady number, not the first one. Run at least five minutes, in the enclosure and at the room temperature you will deploy in. "
     "See [thermal throttling on edge devices](post:thermal-throttling-on-edge-devices), [power, cooling and storage](post:power-cooling-storage-edge-ai-box) and [measuring latency correctly](post:measuring-fps-and-latency-correctly).",
     "One laptop on a desk with its default fan profile. Another chassis will behave differently.", "gpu")

# 9 colour
slug = "grayscale-and-swapped-rgb-yolo-accuracy"
gr, sw = s_("gray"), A("swap_rgb")
bars(f"{slug}.png", ["colour", "BGR/RGB swapped", "grayscale"], [("AP", [base["AP"], sw["AP"], gr["AP"]]), ("AP50", [base["AP50"], sw["AP50"], gr["AP50"]])],
     "Score", "YOLO11s with colour problems", ylim=(0, 0.75))
post("2027-01-09", slug, "What a BGR and RGB Mix-up Costs a YOLO Model",
     f"Swapped colour channels drop YOLO11s AP from {base['AP']:.2f} to {sw['AP']:.2f} without any error message. Grayscale gives {gr['AP']:.2f}. Food classes suffer most.",
     Y, "opencv, preprocessing, colour, bug",
     "OpenCV loads images as BGR. Many libraries expect RGB. Mix them up and the code still runs, still draws boxes and is quietly worse. I measured how much worse.",
     SUB + " For the swap I reversed the channel order before calling `predict()`. For grayscale I converted to one channel and back to three.",
     table(["Input", "AP", "AP50", "Small AP"], [[l, f3(d["AP"]), f3(d["AP50"]), f3(d["AP_small"])] for l, d in (("correct colour", base), ("channels swapped", sw), ("grayscale", gr))])
     + "\n\n" + img(slug, "Bar chart comparing correct colour, swapped channels and grayscale", "1,000 COCO images.")
     + "\n\n## Classes hit hardest by the swap\n\n" + cls_table(None, base, sw, "Correct AP", "Swapped AP")
     + "\n\nThe average hides how uneven this is. Objects recognised by colour, mostly food, lose most of their score while others barely move. A quick visual check on a few people and cars can easily miss the bug.",
     "Compare your pipeline's output on a saved image with a plain `predict()` on the same file. If the scores differ, look at channel order and resizing first. "
     "See [preprocessing mismatches](post:preprocessing-mismatches-that-cost-accuracy), [OpenCV essentials](post:opencv-essentials-for-cv-engineers) and [regression tests for vision pipelines](post:regression-tests-for-vision-pipelines).",
     LIM + " An infrared night image is not the same as a converted grayscale photo.", "acc")

# 10 TTA
tn, ts = A("tta_n"), A("tta_s")
slug = "test-time-augmentation-accuracy-on-coco"
bars(f"{slug}.png", ["AP", "AP50", "small", "medium", "large"], [("YOLO11s", [base[k] for k in ("AP", "AP50", "AP_small", "AP_medium", "AP_large")]),
     ("YOLO11s with augment=True", [ts[k] for k in ("AP", "AP50", "AP_small", "AP_medium", "AP_large")])], "Score", "Test-time augmentation on COCO", ylim=(0, 0.8))
post("2027-01-11", slug, "Is augment=True Worth It? TTA Accuracy on COCO",
     f"Ultralytics test-time augmentation moved YOLO11s AP from {base['AP']:.3f} to {ts['AP']:.3f} on 1,000 COCO images, helping large objects and not small ones.",
     Y, "tta, augmentation, yolo11, accuracy",
     "Test-time augmentation runs the model on scaled and flipped copies of an image and merges the results. It costs time. Here is what it bought.",
     SUB + " The only change was `augment=True`.",
     table(["Run", "AP", "AP50", "AP75", "Small", "Large"], [[l] + [f3(d[k]) for k in ("AP", "AP50", "AP75", "AP_small", "AP_large")] for l, d in
           (("YOLO11n", basen), ("YOLO11n TTA", tn), ("YOLO11s", base), ("YOLO11s TTA", ts))])
     + "\n\n" + img(slug, "Grouped bar chart of small gains from TTA, mostly on large objects", "1,000 COCO images.")
     + f"\n\nFor the nano model the AP change is {tn['AP'] - basen['AP']:+.3f}, which I would call nothing. For the small model it is {ts['AP'] - base['AP']:+.3f}, with large objects up {ts['AP_large'] - base['AP_large']:+.3f}.",
     "I would not use it for live video. A step up in model size gives far more accuracy. It can make sense for offline labelling help. "
     "See [what TTA does and costs](post:test-time-augmentation-for-detection), [RF-DETR 1.13 and TTA](post:rf-detr-1-13-release-test-time-augmentation) and [pseudo labelling with a larger model](post:pseudo-labelling-with-a-larger-model).",
     LIM + " Other augmentation recipes than the Ultralytics one may do better.", "acc")

# 11 NVDEC
D = load("decode_nvdec")["results"]
clips = ["1080p_h264", "1080p_h265", "4k_h264", "4k_h265"]
slug = "nvdec-vs-cpu-video-decode-rtx-3050"
bars(f"{slug}.png", [c.replace("_", " ") for c in clips], [("CPU", [D[c + "_cpu_x4"]["total_fps"] for c in clips]), ("NVDEC", [D[c + "_nvdec_x4"]["total_fps"] for c in clips])],
     "Total frames per second", "Four streams decoded at once with ffmpeg", fmt="{:.0f}")
post("2027-01-11", slug, "NVDEC Was Not Always Faster Than the CPU",
     "ffmpeg decode with and without the NVIDIA decoder on a laptop RTX 3050: the Ryzen CPU won on H.264, the card won on H.265. One to eight streams.",
     E, "nvdec, ffmpeg, video-decoding, h265",
     "Hardware decoding sounds like a free win. On this laptop it depends on the codec.",
     "Twenty second test clips (500 frames) made with ffmpeg's `testsrc2`, decoded to null output, once plain and once with `-hwaccel cuda`. Several streams means several ffmpeg processes at once. Each figure is the median of three runs.",
     table(["Clip", "Streams", "CPU total FPS", "NVDEC total FPS"], [[c.replace("_", " "), n, D[f"{c}_cpu_x{n}"]["total_fps"], D[f"{c}_nvdec_x{n}"]["total_fps"]] for c in clips for n in (1, 4, 8)])
     + "\n\n" + img(slug, "Bar chart: CPU ahead on H.264, NVDEC ahead on H.265, for four streams", "500 frames per stream.")
     + "\n\nFor H.264 the CPU was faster at every stream count. For H.265, which costs the CPU more, NVDEC was ahead. In this setup decoded frames are copied back to system memory, which counts against the card. A pipeline that keeps frames on the GPU could do better, and I did not test that.\n\nNVDEC still has a point when it loses on speed: it leaves the CPU free for the rest of your code.",
     "Test with your own camera streams before deciding. For H.265 cameras try NVDEC first. "
     "See [hardware video decoding on edge devices](post:hardware-video-decoding-on-edge), [GStreamer, ffmpeg or OpenCV](post:gstreamer-ffmpeg-or-opencv) and [OpenCV decode speed for H.264 and H.265](post:opencv-video-decode-speed-h264-h265).",
     "Synthetic clips compress more easily than real scenes. One ffmpeg build and one driver.", "gpu")

# 12 threshold on COCO
TH = M["s"]["thresholds"]
keys = ["0.05", "0.1", "0.2", "0.25", "0.3", "0.4", "0.5", "0.6", "0.7", "0.8"]
slug = "yolo-confidence-threshold-precision-recall-coco"
lines(f"{slug}.png", [float(k) for k in keys], [(n, [TH[k]["person"][n] for k in keys]) for n in ("precision", "recall", "f1")],
      "Confidence threshold", "Score at IoU 0.5", "Person class, YOLO11s on COCO", ylim=(0, 1))
best = max(TH, key=lambda k: TH[k]["person"]["f1"])
post("2027-01-13", slug, "YOLO Person Detection: Precision and Recall by Threshold",
     f"YOLO11s on all COCO val images: at confidence 0.25 it finds {TH['0.25']['person']['recall']:.0%} of labelled people at {TH['0.25']['person']['precision']:.0%} precision. Every threshold listed.",
     Y, "confidence-threshold, person-detection, precision, recall",
     "People counting and intrusion alerts start with one question: at this threshold, how many people are missed and how many boxes are wrong?",
     FULL + " A box counted as correct at IoU 0.5 or more with a labelled box. Crowd regions were ignored.",
     table(["Threshold", "Precision", "Recall", "F1", "Wrong boxes"], [[k, f3(TH[k]["person"]["precision"]), f3(TH[k]["person"]["recall"]), f3(TH[k]["person"]["f1"]), TH[k]["person"]["false"]] for k in keys])
     + "\n\n" + img(slug, "Line chart of precision rising and recall falling for the person class as the threshold rises", "All 5,000 images.")
     + f"\n\nF1 was highest at {best}. Raising the threshold from 0.25 to 0.5 cuts wrong boxes from {TH['0.25']['person']['false']} to {TH['0.5']['person']['false']}, and recall drops from {f3(TH['0.25']['person']['recall'])} to {f3(TH['0.5']['person']['recall'])}. "
     "COCO labels many tiny, half hidden people, so recall here looks lower than it would on a close camera view.",
     "Choose from the cost of a miss against a false alarm, then confirm it on your own footage over time, not single frames. "
     "See [confidence threshold tuning](post:confidence-threshold-tuning), [confidence is not a probability](post:detector-confidence-is-not-a-probability), [alert rules](post:designing-alert-rules) and [counting people with YOLO](post:count-people-with-yolo-and-opencv-beginner-guide).",
     "Photos, not video. COCO labelling misses some people, which can count a correct box as wrong.", "acc")

# 13 blur
slug = "blur-and-motion-blur-yolo-accuracy"
tb, sv, nv = damage([None, "blur1", "blur2", "blur3", "blur5"], ["sharp", "Gaussian sigma 1", "Gaussian sigma 2", "Gaussian sigma 3", "Gaussian sigma 5"])
tb2, mv, _ = damage([None, "motion5", "motion9", "motion15", "motion25"], ["sharp", "motion 5 px", "motion 9 px", "motion 15 px", "motion 25 px"])
bars(f"{slug}.png", ["none", "motion 5", "motion 9", "motion 15", "motion 25"], [("YOLO11s AP", mv)], "AP", "Horizontal motion blur", ylim=(0, 0.55))
post("2027-01-15", slug, "Blur and Motion Blur: How Fast YOLO Accuracy Falls",
     f"A 9 pixel motion blur takes YOLO11s from {base['AP']:.2f} to {s_('motion9')['AP']:.2f} AP on COCO, and 25 pixels to {s_('motion25')['AP']:.2f}. Gaussian blur table too.",
     V, "motion-blur, focus, shutter, yolo11",
     "A moving person under a slow shutter smears across the frame. An out of focus lens softens everything. I simulated both.",
     SUB + " Motion blur is a horizontal line filter of the given length in the original image pixels. Gaussian blur stands in for bad focus.",
     "## Motion blur\n\n" + tb2 + "\n\n" + img(slug, "Bar chart of AP falling steeply as motion blur length grows", "1,000 COCO images.") + "\n\n## Out of focus\n\n" + tb
     + f"\n\nMotion blur does damage early: nine pixels already costs {base['AP'] - s_('motion9')['AP']:.3f} AP. Small objects go first, from {f3(base['AP_small'])} to {f3(s_('motion9')['AP_small'])}.",
     "Set a shutter speed that keeps movement to a few pixels, and add light if the image gets too dark. Check for soft focus with a sharpness alarm. "
     "See [exposure, shutter and gain](post:exposure-shutter-speed-and-gain-for-detection), [detecting a dirty or blurred camera](post:detect-dirty-blocked-moved-camera) and [site surveys](post:site-surveys-before-promising-results).",
     LIM + " Real motion blur affects only the moving object and follows its direction.", "acc")

# 14 GPU batch
B = load("gpu_batch")["results"]
bs = [1, 2, 4, 8, 16, 32]
slug = "yolo-gpu-batch-size-4gb-vram"
lines(f"{slug}.png", bs, [(f"YOLO11{m} FP16", [B[f"yolo11{m}_fp16_b{b}"]["images_per_second"] for b in bs]) for m in "nsm"], "Batch size", "Images per second", "Throughput on a 4 GB RTX 3050", ylim=(0, 360))
post("2027-01-15", slug, "Best YOLO Batch Size on a 4 GB GPU",
     f"YOLO11 n, s and m at batch 1 to 32 on a 4 GB RTX 3050. Throughput flattens by batch 8, and YOLO11m FP32 at 32 runs at half speed as memory runs out.",
     E, "batch-size, gpu, vram, throughput",
     "Batching is how you serve several cameras from one card. Bigger batches add memory and delay, so it is worth knowing where the gain stops.",
     "Forward pass only on random 640 input, FP32 and FP16, median of 30 calls after warm-up, three repeats. Preprocessing and NMS are not included.",
     table(["Batch", "n FP16 img/s", "s FP16 img/s", "m FP16 img/s", "m FP32 img/s", "m FP32 memory (MB)"],
           [[b] + [B[f"yolo11{m}_fp16_b{b}"]["images_per_second"] for m in "nsm"] + [B[f"yolo11m_fp32_b{b}"]["images_per_second"], B[f"yolo11m_fp32_b{b}"]["peak_tensor_mb"]] for b in bs])
     + "\n\n" + img(slug, "Line chart of images per second levelling off after batch 4 to 8", "FP16 forward pass.")
     + f"\n\nMost of the gain arrives by batch 4 or 8. Past that you only add delay: a batch of 32 YOLO11m frames takes {B['yolo11m_fp16_b32']['best_median_ms']:.0f} ms in FP16. "
     f"The FP32 run at 32 took {B['yolo11m_fp32_b32']['best_median_ms'] / 1000:.1f} seconds, with {B['yolo11m_fp32_b32']['peak_tensor_mb']} MB of tensors on a 4096 MB card. My guess is that it spilled into shared memory; it did not raise an out of memory error.",
     "Pick the smallest batch that gets close to peak throughput, then check the delay it adds. Leave memory headroom for decoding and anything else on the card. "
     "See [sharing one accelerator across streams](post:sharing-one-accelerator-across-streams), [scaling to many cameras](post:scaling-to-hundreds-of-camera-streams) and [memory budgets on small boards](post:memory-budgets-on-small-boards).",
     "Card under PyTorch without TensorRT, and after it had warmed up. Batch 1 and 2 figures jumped around more than the larger ones.", "gpu")

# 15 tiling
tl = [("whole image", base), ("2x2 tiles plus whole", A("tile2_full")), ("3x3 tiles plus whole", A("tile3_full")), ("2x2 tiles only", A("tile2_only"))]
slug = "tiled-inference-on-coco-small-objects"
bars(f"{slug}.png", ["whole", "2x2 + whole", "3x3 + whole", "2x2 only"], [("AP", [d["AP"] for _, d in tl]), ("small object AP", [d["AP_small"] for _, d in tl])], "Score", "Tiled inference, YOLO11s", ylim=(0, 0.6))
post("2027-01-16", slug, "Tiling Helped Small Objects Slightly and Broke Large Ones",
     f"Tiled inference on 1,000 COCO images: small object AP edged up from {base['AP_small']:.3f} to {tl[1][1]['AP_small']:.3f} while overall AP fell from {base['AP']:.2f} to {tl[1][1]['AP']:.2f}.",
     Y, "tiling, sahi, small-objects, yolo11",
     "Cutting a frame into tiles makes small objects bigger for the model. It is a popular fix. On ordinary photos it is not a free one.",
     SUB + " Tiles overlapped by 20%, each was run at 640, and all boxes were merged with NMS at 0.6. This is my own simple tiler, not the SAHI library.",
     table(["Method", "AP", "AP50", "Small", "Large"], [[l] + [f3(d[k]) for k in ("AP", "AP50", "AP_small", "AP_large")] for l, d in tl])
     + "\n\n" + img(slug, "Bar chart: overall AP much lower with tiling, small object AP only slightly higher", "1,000 COCO images.")
     + "\n\n## Classes that suffered\n\n" + cls_table(None, base, tl[1][1], "Whole AP", "2x2 AP")
     + "\n\nLarge objects get cut by tile edges and produce partial boxes, and the merge does not remove them because a part overlaps the whole only a little. A better merge rule would reduce this. It would be a different experiment.",
     "Use tiling when objects are truly tiny in a large frame, such as distant people in a 4K view, and measure it on labelled frames from that camera. "
     "See [pixels on target](post:how-many-pixels-on-target-camera-distance-and-lens), [class imbalance and small objects](post:class-imbalance-and-small-objects) and [main stream or substream](post:main-stream-or-substream-for-analytics).",
     LIM + " COCO images are small, so this is not the case tiling was designed for.", "acc")

# 16 dark and bright
slug = "low-light-and-overexposure-yolo-accuracy"
tb, sv, nv = damage([None, "dark60", "dark40", "dark25", "dark15", "dark8"], ["original", "60% brightness", "40%", "25%", "15%", "8%"])
tb2, _, _ = damage([None, "bright60", "bright120"], ["original", "+60 brightness", "+120 brightness"])
bars(f"{slug}.png", ["100%", "60%", "40%", "25%", "15%", "8%"], [("YOLO11s", sv), ("YOLO11n", nv)], "AP", "Darkening the image", ylim=(0, 0.55))
post("2027-01-17", slug, "YOLO in the Dark: Accuracy as Brightness Drops",
     f"Darkening COCO images to 25% barely moves YOLO11s AP. At 8% it falls to {s_('dark8')['AP']:.2f}. Over-bright images hurt sooner than you might expect.",
     V, "low-light, exposure, yolo11, robustness",
     "How dark is too dark for a detector? I scaled the pixel values down and, separately, pushed them up.",
     SUB + " Darkening multiplies every pixel by a factor. Brightening adds a constant, which clips highlights to white.",
     "## Darker\n\n" + tb + "\n\n" + img(slug, "Bar chart: AP nearly flat until 25% brightness, then falling", "1,000 COCO images.") + "\n\n## Brighter\n\n" + tb2
     + f"\n\nDarkness alone is surprisingly survivable. Clipping is not: adding 120 leaves {f3(s_('bright120')['AP'])}, because detail lost to pure white cannot come back.",
     "Do not judge a night scene by darkness alone. The trouble at night is the noise and blur that come with it. Avoid blown out areas by pointing cameras away from lamps and windows. "
     "See [exposure and gain](post:exposure-shutter-speed-and-gain-for-detection), [thermal cameras](post:thermal-cameras-for-detection), and [a night test set](post:night-and-bad-weather-test-set).",
     LIM + " A real dark frame is noisy as well as dim; this test keeps the two apart.", "acc")

# 17 image formats
I = load("image_formats")["results"]
slug = "jpeg-png-webp-speed-and-size-opencv"
keys = ["95", "90", "80", "70", "png", "webp80"]
labs = ["JPEG 95", "JPEG 90", "JPEG 80", "JPEG 70", "PNG", "WebP 80"]
bars(f"{slug}.png", labs, [("encode ms", [I[k]["encode"]["best_median_ms"] for k in keys])], "Milliseconds (lower is better)", "Encoding one COCO photo with OpenCV", fmt="{:.1f}")
post("2027-01-17", slug, "JPEG vs PNG vs WebP in OpenCV: Speed and File Size",
     "Saving detection snapshots? On 300 photos WebP was smaller than JPEG but took about 30 times longer to encode. PNG was the largest and slow too.",
     T, "opencv, jpeg, webp, png",
     "An alert system writes a picture every time something happens. The format decides how much disk it eats and how long the loop waits.",
     "300 photographs from COCO val2017, encoded and decoded in memory with OpenCV. PSNR compares the decoded image with the source.",
     table(["Format", "Mean size (KB)", "Encode (ms)", "Decode (ms)", "PSNR (dB)"], [[l, I[k]["mean_kb"], I[k]["encode"]["best_median_ms"], I[k]["decode"]["best_median_ms"], I[k].get("mean_psnr_db", "lossless")] for l, k in zip(labs, keys)])
     + "\n\n" + img(slug, "Bar chart of encode time, with WebP and PNG far above JPEG", "Median per image.")
     + f"\n\nAt similar quality figures WebP 80 ({I['webp80']['mean_kb']} KB, {I['webp80']['mean_psnr_db']} dB) is smaller than JPEG 80 ({I['80']['mean_kb']} KB, {I['80']['mean_psnr_db']} dB). It also took {I['webp80']['encode']['best_median_ms']:.0f} ms to encode against {I['80']['encode']['best_median_ms']:.1f} ms.",
     "Write JPEG inside the live loop. Convert to WebP later in a background job if disk matters. Keep PNG for masks and test fixtures that must be exact. "
     "See [large files with Git LFS and object storage](post:large-files-git-lfs-dvc-object-storage), [debug overlays](post:debug-overlays-that-help) and [compression and accuracy](post:video-compression-and-detection-accuracy).",
     "Photos already stored as JPEG, so sizes and PSNR differ from a raw camera frame. PSNR is a crude quality measure.", "cpu")

# 18 rotation
fl, r9, r18 = A("flip"), A("rot90"), A("rot180")
slug = "rotated-camera-yolo-accuracy"
bars(f"{slug}.png", ["upright", "mirrored", "90 degrees", "180 degrees"], [("AP", [base["AP"], fl["AP"], r9["AP"], r18["AP"]])], "AP", "YOLO11s on rotated images", ylim=(0, 0.55))
post("2027-01-18", slug, "A Sideways Camera Cuts YOLO Accuracy by More Than Half",
     f"Rotating COCO images 90 degrees took YOLO11s from {base['AP']:.2f} to {r9['AP']:.2f} AP. Mirroring changed almost nothing. Rotate frames upright before detection.",
     Y, "rotation, camera-mounting, yolo11, augmentation",
     "Cameras get mounted sideways in narrow corridors, or upside down under a shelf. A detector trained on upright photos does not like it.",
     SUB + " Images were rotated or mirrored, then the predicted boxes were mapped back before scoring.",
     table(["Image", "AP", "AP50"], [[l, f3(d["AP"]), f3(d["AP50"])] for l, d in (("upright", base), ("mirrored", fl), ("rotated 90 degrees", r9), ("rotated 180 degrees", r18))])
     + "\n\n" + img(slug, "Bar chart: mirrored equals upright, rotated images score under half", "1,000 COCO images.")
     + "\n\n## Classes hit hardest at 90 degrees\n\n" + cls_table(None, base, r9, "Upright AP", "Rotated AP")
     + "\n\nThings that only appear one way up in life, such as a bus or a laptop, lose nearly everything.",
     "Rotate the frame upright in your pipeline, which is one OpenCV call, and rotate zone coordinates to match. If the view is top down, train with rotation augmentation. "
     "See [data augmentation](post:data-augmentation-for-detection), [fisheye and 360 cameras](post:fisheye-and-360-camera-analytics) and [per camera configuration](post:per-camera-configuration-at-scale).",
     LIM + " Only right angles were tested, not a small tilt.", "acc")

# 19 precision formats
h, ox, i8 = A("half"), A("onnx_s"), A("int8_s")
slug = "fp16-onnx-int8-accuracy-yolo11"
rows = [("PyTorch FP32", base), ("PyTorch FP16", h), ("PyTorch FP32, square input", sq), ("ONNX FP32", ox), ("ONNX INT8 dynamic", i8)]
bars(f"{slug}.png", ["FP32", "FP16", "square", "ONNX", "INT8"], [("AP", [d["AP"] for _, d in rows])], "AP", "YOLO11s in different formats", fmt="{:.3f}", ylim=(0, 0.55))
post("2027-01-19", slug, "FP16, ONNX and INT8: What Happens to YOLO Accuracy",
     f"YOLO11s on 1,000 COCO images: FP16 matched FP32, ONNX matched PyTorch at the same input shape, and dynamic INT8 lost {sq['AP'] - i8['AP']:.3f} AP.",
     E, "fp16, int8, onnx, quantization",
     "Speed posts often skip the other half: did the answers change? Here is the accuracy of the same small model in several formats.",
     SUB + " The ONNX runs used a square 640 input on the CPU, so they are compared with a PyTorch run using the same shape.",
     table(["Format", "AP", "AP50", "Small AP"], [[l, f3(d["AP"]), f3(d["AP50"]), f3(d["AP_small"])] for l, d in rows])
     + "\n\n" + img(slug, "Bar chart of nearly equal AP for all formats", "1,000 COCO images.")
     + "\n\nThe INT8 file here is the dynamic quantization from my [earlier INT8 speed test](post:yolo-int8-dynamic-quantization-slower-on-cpu), which made it much slower on this CPU. So it loses a little accuracy and a lot of time. Static quantization with calibration data is a different method and I have not measured it.\n\n"
     "Comparing shapes matters too: the square input scored a little higher than the default rectangular one, a difference that could easily be blamed on an export.",
     "Use FP16 on the GPU without worry. After any export, score both versions with the same input shape. "
     "See [INT8 quantization explained](post:int8-quantization-explained), [exporting to ONNX](post:export-yolo-to-onnx) and [ONNX vs OpenVINO](post:onnx-vs-openvino).",
     LIM, "acc")

# 20 drawing
W = load("drawing_cost")["results"]
slug = "opencv-drawing-cost-boxes-labels"
ks = ["1", "10", "50", "200"]
bars(f"{slug}.png", [k + " boxes" for k in ks], [(l, [W[k][v]["best_median_ms"] for k in ks]) for l, v in (("boxes", "boxes"), ("with labels", "boxes_and_labels"), ("anti-aliased", "boxes_and_labels_antialiased"))],
     "Milliseconds per 1080p frame", "OpenCV drawing cost", fmt="{:.1f}")
post("2027-01-19", slug, "Your Debug Overlay May Be Slower Than You Think",
     f"Drawing on a 1080p frame: 200 labelled boxes take about 5 ms, but blending a filled box per detection took {W['200']['filled_blend_per_box']['best_median_ms']:.0f} ms.",
     T, "opencv, drawing, performance, overlay",
     "Boxes and labels feel free. Mostly they are. One common effect is not.",
     "A 1920x1080 frame, random box positions, OpenCV drawing calls. Each time includes copying the frame first.",
     table(["Boxes", "Copy only", "Boxes", "Boxes and labels", "Anti-aliased", "Blend per box"], [[k] + [W[k][v]["best_median_ms"] for v in ("copy_only", "boxes", "boxes_and_labels", "boxes_and_labels_antialiased", "filled_blend_per_box")] for k in ks])
     + " \n\nAll times are in milliseconds.\n\n" + img(slug, "Bar chart of drawing time growing with box count, anti-aliased highest", "1080p frame.")
     + "\n\nThe translucent fill is slow because `addWeighted` processes the whole frame, and I called it once for each box. Fifty boxes that way cost more than a nano model on a GPU.",
     "If you want translucent boxes, draw them all on one overlay and blend once, or blend only the box region. Skip drawing entirely when nobody is watching. "
     "See [debug overlays that help](post:debug-overlays-that-help), [profiling a pipeline](post:profiling-a-python-vision-pipeline) and [zone intrusion and dwell time](post:zone-intrusion-and-dwell-time).",
     "One CPU and one OpenCV version. Font size and line width change the figures.", "cpu")

# 21 letterbox
st = A("stretch")
slug = "letterbox-vs-stretch-resize-yolo"
bars(f"{slug}.png", ["rectangular (default)", "square letterbox", "stretched to square"], [("AP", [base["AP"], sq["AP"], st["AP"]]), ("small object AP", [base["AP_small"], sq["AP_small"], st["AP_small"]])], "Score", "Three ways to fit an image", ylim=(0, 0.6))
post("2027-01-20", slug, "Letterbox or Stretch? Measuring the Resize Choice for YOLO",
     f"Stretching images to 640x640 instead of letterboxing cost YOLO11s {base['AP'] - st['AP']:.3f} AP on COCO, more on small objects. Square and rectangular padding compared too.",
     Y, "letterbox, preprocessing, resize, yolo11",
     "A wide frame has to be fitted to the model input. You can pad it, keeping shapes, or squash it. Hand written inference code often squashes.",
     SUB + " Ultralytics pads by default. For the stretch run I resized to 640x640 myself and scaled the boxes back.",
     table(["Fit", "AP", "AP50", "Small AP"], [[l, f3(d["AP"]), f3(d["AP50"]), f3(d["AP_small"])] for l, d in (("rectangular padding", base), ("square padding", sq), ("stretched", st))])
     + "\n\n" + img(slug, "Bar chart with stretched input slightly lower than both padded versions", "1,000 COCO images.")
     + "\n\nThe loss is real but moderate. It is the kind of gap that gets blamed on the runtime after porting a model to another language or device.",
     "Match the resize used in training. If the model was trained on stretched images, stretch at inference as well. "
     "See [preprocessing mismatches](post:preprocessing-mismatches-that-cost-accuracy), [preprocessing cost](post:yolo-preprocessing-cost-resize-and-decode) and [customer footage that does not match the demo](post:customer-footage-does-not-match-the-demo).",
     LIM + " Very wide frames are squashed more, and would likely lose more than these photos did.", "acc")

# 22 max_det
ks = [10, 30, 100, 300]
X = [A(f"maxdet_{k}") for k in ks[:3]] + [base]
slug = "max-det-effect-on-yolo-accuracy"
bars(f"{slug}.png", [str(k) for k in ks], [("AP", [x["AP"] for x in X]), ("AP50", [x["AP50"] for x in X])], "Score", "Limit on detections per image", ylim=(0, 0.75))
post("2027-01-21", slug, "What max_det Does to YOLO Accuracy",
     f"Limiting YOLO11s to 10 boxes per image cut AP from {base['AP']:.3f} to {X[0]['AP']:.3f} on COCO. At 100 boxes there was nothing left to gain from 300.",
     Y, "max-det, yolo11, inference, settings",
     "`max_det` caps how many boxes come out of one image. It is easy to set low and forget.",
     SUB + " Only `max_det` changed. The confidence threshold was 0.001, as usual for scoring.",
     table(["max_det", "AP", "AP50", "Small AP"], [[k, f3(x["AP"]), f3(x["AP50"]), f3(x["AP_small"])] for k, x in zip(ks, X)])
     + "\n\n" + img(slug, "Bar chart of AP rising from 10 to 100 boxes then flat", "1,000 COCO images.")
     + "\n\n## Classes that lose at 10\n\n" + cls_table(None, base, X[0], "300 boxes AP", "10 boxes AP")
     + "\n\nThe classes that appear many at a time are the ones cut. At a live threshold such as 0.25 there are far fewer boxes, so the effect would be smaller unless the scene is crowded.",
     "Set the cap well above the busiest scene you expect. For crowds or shelves, check how often the cap is reached and log it. "
     "See [the max_det default change](post:ultralytics-max-det-1000-retina-masks-default-change), [counting lines](post:people-counting-line-crossing) and [evaluating by events](post:evaluate-video-analytics-by-events).",
     LIM, "acc")

# 23 parallel streams
P = load("parallel_streams")["results"]
ks = list(P)
slug = "how-many-1080p-streams-can-a-cpu-decode"
lines(f"{slug}.png", [int(k) for k in ks], [("total frames per second", [P[k]["total_fps"] for k in ks]), ("per stream", [P[k]["fps_per_stream"] for k in ks])], "Streams decoded at once", "FPS", "OpenCV H.264 decode, Ryzen 5 4600H")
post("2027-01-22", slug, "How Many 1080p Streams Can One Laptop CPU Decode?",
     "A Ryzen 5 4600H topped out near 300 decoded 1080p H.264 frames per second in OpenCV, about 12 streams at 25 fps, with nothing left for detection.",
     E, "decoding, multi-camera, opencv, capacity",
     "Before asking how many cameras the model can serve, ask how many the machine can even decode.",
     "A 1080p H.264 test clip of 500 frames, read with `cv2.VideoCapture`, one thread per stream, all started together.",
     table(["Streams", "Total FPS", "FPS per stream"], [[k, P[k]["total_fps"], P[k]["fps_per_stream"]] for k in ks])
     + "\n\n" + img(slug, "Line chart: total FPS flat near 300 from four streams on while per stream FPS falls", "Six cores, twelve threads.")
     + f"\n\nTotal throughput stops rising at about {P['4']['total_fps']} frames per second from four streams on. At 12 streams each gets {P['12']['fps_per_stream']} fps, just enough for a 25 fps camera. At 16 they fall behind.",
     "Budget decoding first. Use the camera's low resolution substream for detection, or decode in hardware. "
     "See [main stream or substream](post:main-stream-or-substream-for-analytics), [hardware decoding](post:hardware-video-decoding-on-edge) and [scaling to many streams](post:scaling-to-hundreds-of-camera-streams).",
     "A synthetic clip at about 6 Mbit/s. Real scenes, higher bitrates and network reading all change the ceiling.", "cpu")

# 24 low resolution
slug = "low-resolution-camera-yolo-accuracy"
tb, sv, nv = damage([None, "lowres75", "lowres50", "lowres35", "lowres25"], ["original", "75% scale", "50% scale", "35% scale", "25% scale"])
bars(f"{slug}.png", ["100%", "75%", "50%", "35%", "25%"], [("YOLO11s", sv), ("YOLO11n", nv)], "AP", "Shrink, then enlarge again", ylim=(0, 0.55))
post("2027-01-23", slug, "How Low Can Camera Resolution Go Before YOLO Suffers?",
     f"Shrinking COCO images and scaling them back: half size costs YOLO11s little, a quarter drops it to {s_('lowres25')['AP']:.2f} AP, with small objects hit hardest.",
     V, "resolution, substream, yolo11, cameras",
     "A substream or a far away zoom gives you fewer real pixels, even if the frame is later scaled up. I measured what that loses.",
     SUB + " Each image was shrunk by the factor and enlarged back to its original size, so only the detail changed.",
     tb + "\n\n" + img(slug, "Bar chart of AP falling slowly to half scale and faster below", "1,000 COCO images.")
     + f"\n\nThe overall score holds well to half scale. Small object AP tells a harsher story: {f3(base['AP_small'])} originally, {f3(s_('lowres50')['AP_small'])} at half and {f3(s_('lowres25')['AP_small'])} at a quarter.",
     "A substream is fine when your objects are large in the view. Check the smallest object you must find before choosing it. "
     "See [main stream or substream](post:main-stream-or-substream-for-analytics), [pixels on target](post:how-many-pixels-on-target-camera-distance-and-lens) and [best cameras for computer vision](post:best-cameras-for-computer-vision).",
     LIM + " COCO images are already modest in size, usually around 640 pixels wide.", "acc")

# 25 GPU input size
Z = load("gpu_sizes")["results"]
sz = [320, 480, 640, 800, 960, 1280]
slug = "yolo-input-size-gpu-latency-rtx-3050"
lines(f"{slug}.png", sz, [(f"YOLO11{m} {p.upper()}", [Z[f"yolo11{m}_{x}"][p]["best_median_ms"] for x in sz]) for m in "ns" for p in ("fp32", "fp16")], "Input size (pixels)", "Milliseconds per forward pass", "RTX 3050 laptop, batch 1", ylim=(0, 50))
post("2027-01-24", slug, "On a GPU, Smaller Input Did Not Make YOLO Faster",
     "YOLO11 n and s on an RTX 3050 took about 13 ms at every input size from 320 to 640. Time only climbs above that, so shrinking the input bought nothing.",
     E, "gpu, input-size, latency, yolo11",
     "On a CPU, a smaller input is an easy speed gain. I expected the same on the GPU and did not get it.",
     "Forward pass only, batch of one, random input, median of 100 calls after warm-up, FP32 and FP16.",
     table(["Input", "n FP32", "n FP16", "s FP32", "s FP16"], [[x] + [Z[f"yolo11{m}_{x}"][p]["best_median_ms"] for m in "ns" for p in ("fp32", "fp16")] for x in sz])
     + "\n\nMilliseconds per call.\n\n" + img(slug, "Line chart flat near 13 ms up to 640, rising only for the small model and larger sizes", "Forward pass only.")
     + "\n\nUp to 640 the time does not move. A single small image does not give the card enough work, so fixed overhead per call dominates. That is my explanation and I have not profiled it. Above 640 the small model in FP32 starts to climb.",
     "For one stream on a GPU, do not shrink the input to save time; you would lose accuracy for nothing. To use the spare capacity, batch several cameras together. "
     "See [latency by input size on CPU](post:yolo-input-size-cpu-latency-measured), [TensorRT speed-up](post:tensorrt-speedup-guide) and [sharing an accelerator](post:sharing-one-accelerator-across-streams).",
     "PyTorch on Windows. TensorRT would likely change the floor. No preprocessing or NMS included.", "gpu")

# 26 interpolation
ip = ["nearest", "linear", "area", "cubic", "lanczos"]
X = [A(f"interp_{k}") for k in ip]
slug = "resize-interpolation-effect-on-yolo"
bars(f"{slug}.png", ip, [("AP", [x["AP"] for x in X]), ("small object AP", [x["AP_small"] for x in X])], "Score", "OpenCV resize method before YOLO11s", fmt="{:.3f}", ylim=(0, 0.6))
post("2027-01-25", slug, "Which OpenCV Resize Interpolation Should Feed YOLO?",
     "Nearest, linear, area, cubic and Lanczos resizing before YOLO11s on 1,000 COCO images. Only nearest was measurably worse. Use linear and move on.",
     Y, "opencv, interpolation, resize, preprocessing",
     "Resize method arguments come up whenever a pipeline is tuned. The accuracy difference is small enough to settle quickly.",
     SUB + " I resized the long side to 640 with each method before passing the image in.",
     table(["Method", "AP", "AP50", "Small AP"], [[k, f3(x["AP"]), f3(x["AP50"]), f3(x["AP_small"])] for k, x in zip(ip, X)])
     + "\n\n" + img(slug, "Bar chart of five nearly equal results with nearest slightly lower", "1,000 COCO images.")
     + f"\n\nNearest loses about {X[1]['AP'] - X[0]['AP']:.3f} AP, more on small objects. The other four are within {max(x['AP'] for x in X[1:]) - min(x['AP'] for x in X[1:]):.3f} of each other.",
     "Use linear. It matches what most training pipelines do. Spend the effort on lighting, camera placement and labels. "
     "See [preprocessing cost](post:yolo-preprocessing-cost-resize-and-decode), [OpenCV essentials](post:opencv-essentials-for-cv-engineers) and [preprocessing mismatches](post:preprocessing-mismatches-that-cost-accuracy).",
     LIM + " With much larger source frames the shrink factor is bigger, and area averaging may matter more.", "acc")

# 27 GPU models fp16
Q = load("gpu_models")["results"]
ms = list(Q)
slug = "fp16-vs-fp32-laptop-gpu-yolo"
bars(f"{slug}.png", [m.replace("yolo11", "YOLO11") for m in ms], [("FP32", [Q[m]["fp32"]["best_median_ms"] for m in ms]), ("FP16", [Q[m]["fp16"]["best_median_ms"] for m in ms])], "Milliseconds per forward pass", "Half precision on an RTX 3050 laptop", fmt="{:.1f}")
post("2027-01-26", slug, "Is FP16 Faster Than FP32? Only for Bigger YOLO Models",
     "On a laptop RTX 3050, FP16 cut YOLO11m and l forward time by 30 to 35%, while n and s ran slightly slower than in FP32. Figures for all four sizes.",
     E, "fp16, half-precision, gpu, yolo11",
     "`half=True` is often suggested as free speed. Whether it is depends on how much work the model gives the card.",
     "Forward pass at 640, batch 1, median of 100 calls after warm-up, repeated three times. Memory is peak tensor memory reported by PyTorch.",
     table(["Model", "FP32 (ms)", "FP16 (ms)", "FP32 memory (MB)", "FP16 memory (MB)"], [[m, Q[m]["fp32"]["best_median_ms"], Q[m]["fp16"]["best_median_ms"], Q[m]["fp32"]["peak_tensor_mb"], Q[m]["fp16"]["peak_tensor_mb"]] for m in ms])
     + "\n\n" + img(slug, "Bar chart: FP16 much faster for m and l, not for n and s", "Batch of one.")
     + "\n\nFor the two small models the time is set by per call overhead, so halving the arithmetic does not show. For the larger two it does. Accuracy did not change in my [format comparison](post:fp16-onnx-int8-accuracy-yolo11).",
     "Turn FP16 on for medium and large models. For small ones it saves little time at batch one, though it can help once you batch. "
     "See [TensorRT speed-up](post:tensorrt-speedup-guide), [choosing a model size](post:choosing-yolo-model-size) and [measuring latency](post:measuring-fps-and-latency-correctly).",
     "One card and one PyTorch build. The memory figures for some runs include cache effects and are not all comparable.", "gpu")

# 28 dnn vs ort
R = load("dnn_vs_ort")["results"]["yolo11s.onnx"]
slug = "opencv-dnn-vs-onnx-runtime-yolo"
bars(f"{slug}.png", ["ONNX Runtime", "OpenCV dnn"], [("ms", [R["onnxruntime"]["best_median_ms"], R["opencv_dnn"]["best_median_ms"]])], "Milliseconds", "YOLO11s ONNX on a CPU, 6 threads", fmt="{:.0f}")
post("2027-01-27", slug, "OpenCV dnn vs ONNX Runtime for YOLO11",
     f"The same YOLO11s ONNX file took {R['onnxruntime']['best_median_ms']:.0f} ms in ONNX Runtime and {R['opencv_dnn']['best_median_ms']:.0f} ms in OpenCV dnn on a Ryzen 5 CPU, with near identical outputs.",
     T, "opencv, onnx-runtime, yolo11, deployment",
     "OpenCV can run ONNX models itself, which removes a dependency. The question is what you pay in speed, and whether the answers match.",
     "One YOLO11s export, a random 640 input, six threads for both, median of 20 calls, three repeats.",
     table(["Runtime", "Best median (ms)", "Worst median (ms)"], [["ONNX Runtime", R["onnxruntime"]["best_median_ms"], R["onnxruntime"]["worst_median_ms"]], ["OpenCV dnn", R["opencv_dnn"]["best_median_ms"], R["opencv_dnn"]["worst_median_ms"]]])
     + "\n\n" + img(slug, "Bar chart with ONNX Runtime faster than OpenCV dnn", "CPU, six threads.")
     + f"\n\nThe largest difference between the two output arrays was {R['max_abs_output_difference']:.5f}, which is rounding noise. So this is a speed choice only: OpenCV took about {R['opencv_dnn']['best_median_ms'] / R['onnxruntime']['best_median_ms']:.1f} times as long.",
     "Use ONNX Runtime if speed matters. OpenCV dnn is reasonable for a small tool where one less package is worth a slower model. "
     "See [exporting to ONNX](post:export-yolo-to-onnx), [PyTorch against ONNX Runtime](post:pytorch-vs-onnx-runtime-yolo11-n-s-m) and [CPU inference options](post:cpu-only-inference-openvino-onnx-runtime).",
     "One model, one CPU, OpenCV 5.0 from pip. Other builds of OpenCV can use other backends.", "cpu")

# 29 GPU pipeline
L = load("gpu_pipeline")["results"]
slug = "gpu-video-pipeline-fps-reader-thread"
bars(f"{slug}.png", ["YOLO11n", "YOLO11s", "YOLO11m"], [("GPU, one thread", [L[f"yolo11{m}_gpu_serial"]["fps"] for m in "nsm"]), ("GPU, reader thread", [L[f"yolo11{m}_gpu_reader_thread"]["fps"] for m in "nsm"]),
     ("CPU, one thread", [L[f"yolo11{m}_cpu_serial"]["fps"] for m in "nsm"])], "Frames per second", "1080p file, decode plus predict", fmt="{:.0f}")
post("2027-01-28", slug, "GPU Video Pipeline: Where the FPS Actually Goes",
     "Decoding a 1080p file and running YOLO11 on an RTX 3050 gave 41 to 53 fps, not the 70 plus the forward pass suggests. A reader thread helped a little.",
     E, "pipeline, gpu, threading, fps",
     "A forward pass of 13 ms sounds like 75 frames per second. A real loop also reads, resizes and filters.",
     "A 1080p H.264 test clip read with OpenCV, `predict()` on every frame, first in one loop and then with a second thread reading into a small queue.",
     table(["Model and device", "One thread (FPS)", "Reader thread (FPS)"], [[f"YOLO11{m} {d}", L[f"yolo11{m}_{d}_serial"]["fps"], L[f"yolo11{m}_{d}_reader_thread"]["fps"]] for m in "nsm" for d in ("gpu", "cpu")])
     + "\n\n" + img(slug, "Bar chart of GPU pipeline FPS in the 40s and 50s with CPU far lower for larger models", "End to end.")
     + "\n\nDecoding and the steps around the model take a large share of each frame. The nano model was not faster than the small one here, which again shows that the model is not the limit on this card.",
     "Time the whole loop before choosing a model. If the model is not the slow part, a bigger one may cost you nothing. "
     "See [profiling a pipeline](post:profiling-a-python-vision-pipeline), [the CPU threaded capture test](post:yolo-threaded-capture-pipeline-measured) and [GPU against CPU](post:laptop-rtx-3050-vs-cpu-yolo11-speed).",
     "The test clip has no real objects, so NMS had almost nothing to do. A busy scene will be slower.", "gpu")

# 30 import memory
R = load("import_memory")["results"]["yolo11s.onnx"]
names = ["python", "numpy", "cv2", "onnxruntime", "torch", "ultralytics", "session", "after_first_run"]
labs = ["Python", "numpy", "OpenCV", "ONNX Runtime", "torch", "Ultralytics", "model session", "first run"]
slug = "python-import-memory-torch-opencv-onnxruntime"
bars(f"{slug}.png", labs, [("MB", [R[n] for n in names])], "Resident memory (MB), cumulative", "Memory after each step", fmt="{:.0f}", rotate=30)
post("2027-01-29", slug, "Importing torch Costs More Memory Than the Model",
     f"In one Python process, importing torch added {R['torch'] - R['onnxruntime']} MB of memory. A YOLO11s ONNX session added {R['session'] - R['ultralytics']} MB. Drop torch on small devices.",
     E, "memory, onnx-runtime, torch, edge",
     "On a board with little RAM, the libraries can take more than the model. I printed memory use after each import.",
     "One fresh process on Windows, importing in the order shown, then loading a YOLO11s ONNX file and running it once. Each figure is resident memory at that point.",
     table(["After", "Resident memory (MB)"], [[l, R[n]] for l, n in zip(labs, names)])
     + "\n\n" + img(slug, "Bar chart with a large jump in memory at the torch import", "Cumulative.")
     + "\n\nEverything up to ONNX Runtime fits in under 100 MB. Torch is the big step. If inference runs through ONNX Runtime, you do not need torch or Ultralytics in the deployed service at all, as long as you write the pre and post processing yourself.",
     "For a tight memory budget, export to ONNX and leave training libraries out of the runtime image. Test that your own preprocessing matches. "
     "See [memory budgets on small boards](post:memory-budgets-on-small-boards), [dockerizing a vision app](post:dockerize-a-computer-vision-app) and [preprocessing mismatches](post:preprocessing-mismatches-that-cost-accuracy).",
     "A single run on Windows. Linux and ARM builds have different sizes, and import order changes what each step is charged with.", "cpu")

# every internal link must point to a post that exists and is already out on that date
dates = {p.stem: re.search(r"^date: (\S+)", p.read_text(encoding="utf-8"), re.M).group(1) for p in POSTS.glob("*.md")}
bad = [(s, d, t, dates.get(t)) for d, s, text in MADE for t in re.findall(r"\(post:([a-z0-9-]+)\)", text) if t not in dates or dates[t] > d]
few = [(s, len(set(re.findall(r"\(post:([a-z0-9-]+)\)", text)))) for _, s, text in MADE if len(set(re.findall(r"\(post:([a-z0-9-]+)\)", text))) < 3]
print("posts", len(MADE), "words", min(len(t.split()) for *_, t in MADE), max(len(t.split()) for *_, t in MADE))
print("bad links", *bad, sep="\n")
print("few links", few)
