---
title: "Running Object Detection in the Browser with ONNX Runtime Web"
description: "Run object detection in the browser with ONNX Runtime Web: how WASM and WebGPU execution works, model size limits, pre-processing and privacy benefits."
category: "Edge Hardware and Deployment"
date: 2026-10-24
updated: 2026-12-11
tags: [onnx, browser, wasm, javascript, demos]
---

You can run a trained detector entirely inside a web page. The model file downloads to the visitor's browser, and inference runs on their device. No server receives the images. This is useful for demos, privacy-sensitive tools and cheap hosting. It also has real limits, which you should know before you start.

This article explains how ONNX Runtime Web works, what to expect, how to prepare a model and what can go wrong.

## How it works

ONNX Runtime Web (the `onnxruntime-web` package) is a JavaScript build of ONNX Runtime. It loads an `.onnx` model and runs it using one of several execution backends:

- **WASM (WebAssembly):** runs on the CPU. It works in almost every modern browser and is the safest default. It can use multiple threads and SIMD where the browser supports them.
- **WebGL:** an older GPU path using graphics shaders. It is in maintenance mode, so use WebGPU for new work.
- **WebGPU:** a newer GPU path. It can be much faster on supported browsers and devices, but support varies, so check the current browser compatibility and the ONNX Runtime Web documentation.

You choose providers in order of preference, and the runtime falls back if one is unavailable. Which one wins depends on the browser, device and model, so test on the devices your users have.

![Flowchart starting from executionProviders webgpu then wasm. If WebGPU is available, the GPU path is used. If not, WASM runs on the CPU: if the page is cross-origin isolated it is multi-threaded, otherwise single-threaded and slowest. A note says cross-origin isolation needs COOP and COEP headers that some static hosts cannot set.](img:onnx-runtime-web-in-the-browser-provider-fallback.png "The same page can run on the GPU, multi-threaded WASM or single-threaded WASM depending on the visitor's browser and the headers your host sends.")

## The pipeline

The steps are the same as in any ONNX deployment:

1. Get an image from a file input, an image element or the camera.
2. Pre-process it: letterbox resize, RGB, scale to 0-1, channel-first layout.
3. Run the model.
4. Decode the output and apply non-maximum suppression.
5. Draw boxes on a canvas.

The model export and decoding details are the same as in [exporting YOLO to ONNX and running it with ONNX Runtime](post:export-yolo-to-onnx). The big difference is that you now write pre- and post-processing in JavaScript, with no NumPy or OpenCV. Canvas APIs handle resizing and pixel access, and you write NMS yourself or use a small library.

![Diagram: a static web host with HTML, JavaScript, the WASM runtime and model.onnx sends files down once to the visitor's browser. Inside the browser, camera or image file, pre-process on a canvas, ONNX Runtime Web, decode and NMS in JavaScript, and draw boxes on a canvas all run on the visitor's device.](img:onnx-runtime-web-in-the-browser-data-flow.png "Only static files travel, and only from the host to the browser. The whole detection pipeline runs on the visitor's device, so the image does not need to be uploaded.")

A skeleton for loading and running a model:

```javascript
import * as ort from "onnxruntime-web";

const session = await ort.InferenceSession.create("model.onnx", {
  executionProviders: ["wasm"],
});

// input: Float32Array in NCHW order, e.g. [1, 3, 640, 640]
const tensor = new ort.Tensor("float32", input, [1, 3, 640, 640]);
const results = await session.run({ [session.inputNames[0]]: tensor });
const output = results[session.outputNames[0]];
```

Read `session.inputNames` and `session.outputNames` instead of hard-coding names, and check `output.dims` against what you expect. To try the GPU first, import from `onnxruntime-web/webgpu` and put `"webgpu"` before `"wasm"` in the provider list ([WebGPU guide](https://onnxruntime.ai/docs/tutorials/web/ep-webgpu.html)).

## Preparing the model

### Keep it small

The visitor must download the model. A large file means a slow first load and a poor experience on mobile data. Options:

- Use the smallest YOLO size that meets your accuracy target. See [choosing a YOLO model size](post:choosing-yolo-model-size).
- Use a smaller input size, such as a lower `imgsz`, if the objects are large enough.
- Consider FP16 or quantized models. Support depends on the backend, and some operators may not be available in every provider, so test each option in the browsers you target.
- Serve the file with compression where your host supports it, and rely on browser caching so the download happens once.

Browsers also limit memory per tab. Very large models can fail on phones. Test on a low-end device, not just your laptop.

### Export settings

Use a fixed input shape unless you need otherwise, since fixed shapes are simpler and often better supported. Check that the exported graph uses only operators that the web runtime supports. If a model fails to load, the error message usually names the unsupported operator or shape problem.

## Limits to expect

- **Speed varies a lot.** Phones, laptops and desktops differ widely. WASM on a modest phone may give a low frame rate with a medium model. Do not promise real-time on all devices. For image upload demos this rarely matters; for live camera input it does.
- **First load cost.** The runtime files and the model both download. Show a loading indicator.
- **Threading needs a special setup.** Multi-threaded WASM relies on `SharedArrayBuffer`, which browsers enable only on cross-origin isolated pages, using specific HTTP headers (COOP and COEP). Some static hosts do not let you set custom headers. Without them, the runtime falls back to a single thread and runs slower. Check your host's capabilities.
- **No built-in video decoding for RTSP.** Browsers do not play RTSP streams directly. Use the device camera or an uploaded video file.
- **Camera access needs HTTPS** and user permission.
- **Your code is public.** Anyone can download the model. Do not ship a model you cannot share. Remember licence terms: Ultralytics YOLO models are AGPL-3.0, with a commercial licence available from Ultralytics, so check the current licence before publishing a model in a public page.

## What I measured in Chrome

To put numbers on "speed varies", I timed YOLO11s in Chrome 158 on my own laptop: an AMD Ryzen 5 4600H (6 cores, 12 threads) with integrated Radeon graphics, Windows 11. The runtime is `onnxruntime-web` 1.31.1. The model is YOLO11s exported to ONNX at three fixed input sizes, a 38 MB file each. Each figure is the median of 30 forward passes after 5 warm-up passes, with a random input. It is the forward pass only, with no pre-processing, NMS or drawing.

I ran every setup two or three times. The laptop was not idle and the runs differ, so the table gives the lowest and highest median I saw, not one tidy number.

| Setup | 320x320 | 480x480 | 640x640 |
|---|---|---|---|
| WASM, 1 thread (page not cross-origin isolated) | 230 to 448 ms | 639 to 956 ms | 1241 to 1367 ms |
| WASM, 4 threads (isolated, the runtime's default here) | 129 to 175 ms | 265 to 337 ms | 447 to 585 ms |
| WASM, 8 threads (isolated, one run) | 131 ms | 240 ms | 306 ms |
| WebGPU, integrated Radeon | 56 to 61 ms | 91 to 108 ms | 152 to 187 ms |

What I take from it:

- **The headers matter more than I expected.** The same page, model and laptop went from over a second per frame at 640 to about half a second, only because the server sent COOP and COEP and the runtime could use four threads.
- **More threads helped the large input, not the small one.** Going from 4 to 8 threads did nothing at 320 and cut the 640 time by roughly a third. That is from a single 8-thread run, so treat it as a hint.
- **WebGPU was the fastest by a wide margin, even on integrated graphics.** Chrome picked the integrated Radeon, not the laptop's NVIDIA card, and it was still about three times faster than 4-thread WASM at 640.
- **The first WebGPU call is slow.** The first run of the first model took 2.7 seconds in one session and 0.2 seconds in another, against about 60 ms once warm. Run a warm-up pass before you show anything.
- **The browser is well behind native.** The same 640 model takes about 118 ms in native ONNX Runtime on this CPU ([my CPU runtime comparison](post:onnx-vs-openvino)). 4-thread WASM was four to five times slower.
- **Input size is the cheapest lever.** Dropping from 640 to 320 cut the time to about a third or less in every setup.

On this laptop, YOLO11s at 640 on WASM is around one to two frames per second, which is fine for a photo upload and not for live video. At 320 with threads, or with WebGPU, it becomes usable for a camera demo. A phone will be slower than this, and I have not measured one. The page and the small server I used are in the blog's repository under `tools/bench/ortweb`.

## Privacy benefits

Client-side inference means the image never leaves the device. For tools that handle photos of people, documents or private spaces, this is a strong benefit and a simple thing to explain to users: "Your image is processed in your browser and is not uploaded."

Be accurate about it, though. State this only if it is true. If your page also sends analytics, error reports or results to a server, say so. Loading the page itself still lets the host see ordinary web traffic. For the wider picture on responsible camera systems, see [privacy and ethics in camera analytics](post:privacy-and-ethics-camera-analytics).

## Performance tips

- Create the session once and reuse it.
- Run a warm-up inference before showing results, because the first call includes setup cost.
- Resize with a canvas at the model input size to avoid processing large images.
- Run inference off the main thread, for example in a Web Worker, so the interface stays responsive.
- Limit analysis rate for live video. Processing every third frame may be fine and saves battery.
- Test with the browser's performance tools and not only a stopwatch. See [measuring FPS and latency correctly](post:measuring-fps-and-latency-correctly) for the general method; the same ideas apply.

## Hosting

Because everything is static files (HTML, JavaScript, the runtime's WASM files and the model), you can host it on static hosting. A free option is described in [hosting computer vision demos on GitHub Pages](post:host-cv-demos-free-on-github-pages). If you want your own address, a [domain name and hosting](aff:domain_host) service can serve the same files. Check file size limits and header options on any host you choose.

## When to use something else

Browser inference is a poor fit when you need to process many camera streams, run large models, keep strict accuracy on small objects or control the hardware. In those cases, run inference on a server or an edge device. Use the browser for demos, education, lightweight tools and privacy-first apps.

## Key points

- ONNX Runtime Web runs ONNX models in the browser with WASM, and with GPU backends where supported.
- You write pre-processing, decoding and NMS in JavaScript.
- Model size drives load time and memory use, so pick the smallest model that works.
- Speed depends heavily on the user's device; test on weak hardware. On my laptop, YOLO11s at 640 took about 0.5 s with 4-thread WASM and under 0.2 s with WebGPU.
- Multi-threading needs cross-origin isolation headers.
- Client-side processing helps privacy, but describe your data flow accurately.
- Check the model licence before publishing it in a public page.

## Next steps

Read [Host Computer Vision Demos for Free on GitHub Pages](post:host-cv-demos-free-on-github-pages) to publish your demo, and [Export YOLO to ONNX](post:export-yolo-to-onnx) for the model side.

Primary reference: the [ONNX Runtime Web tutorials](https://onnxruntime.ai/docs/tutorials/web/).
