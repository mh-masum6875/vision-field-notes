---
title: "ONNX Runtime Graph Optimization and Threading Options Measured on YOLO11s"
description: "YOLO11s on a laptop CPU: ONNX Runtime graph optimization off 215 ms, default 140 ms, plus parallel execution mode and spinning off, with the noise shown."
category: "Edge Hardware and Deployment"
date: 2027-01-01
tags: [onnx-runtime, yolo, cpu, benchmark, graph-optimization, threads, latency]
---

ONNX Runtime has a handful of session options that people copy from tutorials: the graph optimization level, the execution mode, and a setting called spinning. I wanted to see what each one does to a YOLO model on a CPU, so I timed them on the same model on the same machine. The result is a worked example. One laptop, one model, and the numbers are noisy, which I will show.

## What I measured

- **Machine:** AMD Ryzen 5 4600H laptop (6 cores, 12 threads), Windows 11, CPU only (the laptop's RTX 3050 was not used).
- **Software:** Ultralytics 8.4.214 (used for the export), ONNX Runtime 1.32.0, PyTorch 2.14.1 (CPU build).
- **Model and input:** YOLO11s exported to ONNX at 640 x 640 (opset 17, no simplification), batch 1, random input, forward pass only.
- **Common settings:** 6 intra-op threads, `inter_op_num_threads` set to 1, CPU execution provider.
- **Configurations:** graph optimization level `ORT_DISABLE_ALL`, `ORT_ENABLE_BASIC`, `ORT_ENABLE_EXTENDED` and `ORT_ENABLE_ALL` (the default); then `ORT_PARALLEL` execution mode, and `session.intra_op.allow_spinning` set to `"0"`. The last two were run with the default optimization level.
- **Method:** for each configuration, 5 warm-up runs and then 20 timed runs, repeated 3 times. I report the median of each repeat, as the best repeat and the worst repeat.
- **Caveat, and it matters here:** other programs were running on the laptop, and this experiment ran in a noisier period than my other ones. Absolute times moved between experiments hours apart: the same YOLO11s forward pass at 640 measured about 154 ms in the model size test, about 156 ms in the PyTorch comparison, and 140 ms here for the default settings. Trust ratios and shapes more than single numbers.

## Results

![Bar chart of the best median forward pass latency of YOLO11s in ONNX Runtime: 215 ms with optimization off, 204 ms basic, 188 ms extended, 140 ms all (default), 182 ms in parallel execution mode and 176 ms with spinning off. Whiskers reach the worst repeat: 231, 308, 253, 180, 195 and 183 ms.](img:onnx-runtime-graph-optimization-options-measured.png "Bar is the best median of three repeats, the whisker reaches the worst. One laptop with other programs running, a noisier period than my other experiments.")

| Configuration | Best median (ms) | Worst median (ms) | Worst vs best |
|---|---|---|---|
| Optimization off | 214.7 | 231.1 | +8% |
| Basic | 204.5 | 308.0 | +51% |
| Extended | 188.1 | 252.7 | +34% |
| All (default) | 140.1 | 179.7 | +28% |
| Parallel execution mode | 181.9 | 194.8 | +7% |
| Spinning off | 176.0 | 183.0 | +4% |

## What it shows

**The default optimization level was the fastest, by a clear margin in the best case.** 214.7 ms with optimization off against 140.1 ms with the default is a ratio of 1.53, or about 35 percent less time per frame. Nothing here suggests turning optimization off for speed.

**The steps in between were smaller.** Basic was about 5 percent faster than off in the best case (204.5 against 214.7), extended about 12 percent (188.1), and the last step to the default level was the largest, from 188.1 to 140.1 ms. I did not inspect the optimized graphs, so I cannot say which rewrites account for which part. What the documentation says about each level is below.

**The spreads are large.** The worst repeat for basic was 308 ms, 51 percent above its best, and extended and the default were 34 and 28 percent above theirs. That is far more than I saw in other experiments, and it is why I mention the noisier period. With spreads like this, the gap between off and basic (215 against 204, with off worst at 231 and basic worst at 308) is not something I would act on. The gap between the default and everything else in the best case is bigger than the noise I saw, but note that the default's worst repeat (179.7) is about the same as the best of parallel mode (181.9) and spinning off (176.0). So in a bad repeat, the default looked no better than the other two.

**Parallel mode and spinning off were both slower than the default in this test.** 181.9 ms against 140.1 for parallel mode is 1.30 times, and 176.0 against 140.1 for spinning off is 1.26 times. Their spreads were the smallest in the table (7 and 4 percent), which makes those two results less noisy than the others, but they were also run after the optimization levels, so I cannot rule out a drift in background load. I did not alternate the order.

## What the options do, from the documentation

- **Graph optimization levels.** The [ONNX Runtime graph optimization page](https://onnxruntime.ai/docs/performance/model-optimizations/graph-optimizations.html) describes them. *Basic* does semantics-preserving rewrites such as constant folding, removing redundant nodes and simple fusions such as Conv with Add, Mul or BatchNorm. *Extended* adds more complex fusions; for the CPU it lists GEMM with activation, MatMul with Add and Conv with activation. *All* adds layout optimizations, currently NCHWc, which changes the memory layout for CPU nodes. Per the page, all optimizations are enabled by default. A model optimized offline in the NCHWc layout needs a CPU with the same instruction set, so keep that in mind before saving an optimized model for another machine.
- **Execution mode.** The [thread management page](https://onnxruntime.ai/docs/performance/tune-performance/threading.html) says sequential mode (the default) runs operators one after another, and parallel mode runs independent operators at the same time. It says parallel mode usually helps models with many branches and can hurt models without them. Inter-op threads, the ones that run separate operators, are only used in parallel mode.
- **Spinning.** The same page says `allow_spinning` (on by default) makes idle threads busy-wait for work instead of sleeping, which "provides faster inference but consumes more CPU cycles, resources, and power." It suggests turning it off for power-constrained devices or when sessions share a machine. My result, slower with spinning off, fits that description.

Two cautions on my own test. First, I did not check which fusions applied to YOLO11s, so connecting the 188 to 140 ms step to the NCHWc layout is a likely explanation that I did not test. Second, I set `inter_op_num_threads` to 1 for every configuration, including parallel mode. Because inter-op threads are what parallel mode uses, my parallel result is for a restricted setup and says little about what a tuned inter-op count could do. YOLO is mostly a chain of layers with a few branches, so I would not expect a big win, but I did not test it.

## What to do with it

- **Leave the optimization level at the default** unless you have a measured reason. On this model that was the best setting.
- **Leave spinning on for a dedicated inference machine.** Consider turning it off when several sessions or other programs share the CPU, or when power matters. Test it, because here it cost about 26 percent in a single-session case.
- **Do not turn on parallel execution mode for YOLO by default.** If you want to try it, also set an inter-op thread count above 1 and time it.
- **Set the intra-op thread count deliberately.** How many threads to use is covered in [How Many CPU Threads Does YOLO Need?](post:yolo-cpu-threads-how-many). The choice of runtime is in [CPU-Only Inference: OpenVINO and ONNX Runtime](post:cpu-only-inference-openvino-onnx-runtime).
- **Repeat before you trust a small gap.** For how to do it, see [Measuring FPS and Latency Correctly](post:measuring-fps-and-latency-correctly). For where a whole pipeline spends its time, see [how many FPS YOLO gets on a CPU](post:yolo-cpu-fps-measured-on-a-laptop). Startup behaviour of the same runtime is in [the cold start and memory test](post:yolo-cold-start-and-memory-onnx-runtime).

## Limits of this test

- One model (YOLO11s), one input size (640), 6 intra-op threads, one CPU.
- Random input and the forward pass only. No decoding of boxes, no NMS.
- Three repeats of 20 runs, with large worst-to-best spreads in some configurations, in a noisier period than the others.
- The configurations ran in the order in the table. I did not alternate.
- Parallel mode was tested only with one inter-op thread.
- I did not inspect the optimized graphs and I did not measure accuracy. Optimization levels are meant to preserve results, but I did not check the outputs here.
- This ran only on the CPU execution provider. The documentation says some fusions apply to other providers, which I did not test.

## Run it yourself

The script is [week_suite2.py in the blog's repository](https://github.com/mh-masum6875/vision-field-notes/blob/main/tools/bench/week_suite2.py), and the raw numbers are in [the results folder](https://github.com/mh-masum6875/vision-field-notes/tree/main/tools/bench/results_2026-12-25) as `graph_opt.json`. The function `graph_opt` builds one session per configuration from the same ONNX file. It expects the YOLO11s export made by `week_suite.py` to exist in the work folder.

## Summary

On a 6-core laptop CPU, YOLO11s in ONNX Runtime took 215 ms per frame with graph optimization off and 140 ms with the default level, about 35 percent less. Parallel execution mode (181.9 ms, with one inter-op thread) and spinning off (176.0 ms) were both slower than the default here. The repeat spreads were large in this noisier experiment, so I would trust the default-versus-off result and treat the small gaps as unproven.
