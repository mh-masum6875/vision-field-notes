"""MJPEG vs H.264: size, decode speed and PSNR on files.
Usage: python week_suite3_mjpeg_h264.py workdir outdir
This does not measure network latency or glass-to-glass latency (no real camera, no network, no clock sync).
It measures what the codec choice costs on the receiving PC: bitrate at similar visual quality, decode time per frame,
(a local RTSP first-frame test was tried and dropped, see the note in the JSON).
Source: ffmpeg testsrc2 test pattern 1280x720 at 25 fps, 10 s (synthetic, so bitrates are only indicative)."""
import json, platform, statistics, subprocess, sys, time
from pathlib import Path
import cv2

work, out = Path(sys.argv[1]), Path(sys.argv[2]); work.mkdir(parents=True, exist_ok=True); out.mkdir(parents=True, exist_ok=True)
src = work / "src_720p.mp4"
if not src.exists():
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=25:duration=10",
                    "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", str(src)], check=True)
variants = {
    "h264_main_3M": ["-c:v", "libx264", "-preset", "veryfast", "-b:v", "3M", "-pix_fmt", "yuv420p"],
    "h264_main_1M": ["-c:v", "libx264", "-preset", "veryfast", "-b:v", "1M", "-pix_fmt", "yuv420p"],
    "mjpeg_q3": ["-c:v", "mjpeg", "-q:v", "3", "-pix_fmt", "yuvj420p"],
    "mjpeg_q8": ["-c:v", "mjpeg", "-q:v", "8", "-pix_fmt", "yuvj420p"],
}
res = {}
for name, args in variants.items():
    ext = "avi" if name.startswith("mjpeg") else "mp4"
    f = work / f"{name}.{ext}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), *args, str(f)], check=True)
    # decode speed from file
    fps = []
    for _ in range(3):
        cap = cv2.VideoCapture(str(f)); n = 0; a = time.perf_counter()
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            n += 1
        fps.append(n / (time.perf_counter() - a)); cap.release()
    # psnr vs source
    p = subprocess.run(["ffmpeg", "-loglevel", "info", "-i", str(f), "-i", str(src), "-lavfi", "psnr", "-f", "null", "-"], capture_output=True, text=True)
    psnr = [l for l in p.stderr.splitlines() if "average:" in l]
    psnr = float(psnr[-1].split("average:")[1].split()[0]) if psnr else None
    res[name] = {"file_mb": round(f.stat().st_size / 2**20, 2), "mbit_per_s": round(f.stat().st_size * 8 / 10 / 1e6, 1),
                 "decode_fps_best": round(max(fps), 1), "decode_fps_worst": round(min(fps), 1), "frames": n, "psnr_db_vs_source": psnr}
    print(name, res[name], flush=True)

(out / "mjpeg_vs_h264.json").write_text(json.dumps({"env": {"cv2": cv2.__version__, "platform": platform.platform(),
    "cpu": "Ryzen 5 4600H (6 cores / 12 threads)"}, "note": "synthetic 720p25 test pattern, files not streams; no network, no camera. A local RTSP first-frame test was tried with ffmpeg in listen mode and OpenCV never connected within 30 s, so it is not reported",
    "files": res}, indent=1))
print("ALL DONE")
