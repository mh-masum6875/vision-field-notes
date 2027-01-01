---
title: "GPT-6.3 Astra Video Understanding: Access, Cost and Limits"
description: "GPT-6.3 Astra can now read video and audio. Who gets it, what a clip costs in the API, and whether it fits camera analytics."
category: "AI Tools"
date: 2026-12-12
tags: [news, openai, gpt-6-3-astra, video-understanding, llm-api, video-analytics]
retired: true
---

GPT-6.3 Astra can watch a video file and listen to its sound, but you need a paid ChatGPT plan, an eligible work or school account, or API credit to use it. OpenAI released it on 11 December 2026. In the API it costs $8 per million input tokens, and every frame it looks at is billed. That suits questions about short clips. It does not suit watching a camera all day.

*Last checked 12 December 2026.* The main sources are OpenAI's [launch post](https://openai.com/index/introducing-gpt-6-3-astra/), the [model page](https://developers.openai.com/api/docs/models/gpt-6.3-astra) and the [video understanding guide](https://developers.openai.com/api/docs/guides/tools-video-understanding).

## What changed

Earlier OpenAI models handled recordings through other tools, for example by extracting frames or transcribing speech. According to the launch post, this model takes sound in directly as tokens and can encode video frames together, which uses fewer tokens than treating each frame alone.

It also does not read the whole file at one fixed rate. It has a tool called `video_read`. The model asks for a time range, a frame rate and a frame size, looks at the result, and can go back to a segment for more frames. The guide says GPT-6.3 Astra is the only model that supports this today.

[Interesting Engineering](https://interestingengineering.com/ai-robotics/openai-gpt-6-3-astra-native-audio-video) reports OpenAI's figures for LVBench, a test on hour-long videos: 90.6% against 89.5% for GPT-6.2 Astra, with the cost per answer down from $5.11 to $0.26. So the accuracy gain is small and the cost drop is the bigger claim. These are OpenAI's own numbers.

## Who can use it

| Where | Access on 12 December 2026 |
|---|---|
| ChatGPT and Codex | The model is rolling out to Plus, Pro, Business, Edu and Enterprise |
| Video upload in ChatGPT | ChatGPT Work and Codex, for eligible Plus, Pro, Business and Enterprise users |
| OpenAI API | `gpt-6.3-astra`, with video through the Responses API |
| GitHub Copilot | Pro+, Max, Business and Enterprise |

The [ChatGPT release notes](https://help.openai.com/en/articles/6825453-chatgpt-release-notes) do not list the Free plan for this model. They also leave Edu off the video line, even though Edu gets the model itself. If your university gives you an Edu account, check before you plan work around video.

Students on Copilot do not get to choose it either. [GitHub's announcement](https://github.blog/changelog/2026-12-11-gpt-6-3-astra-in-github-copilot/) does not list Copilot Pro or Copilot Student, and GitHub's [model list](https://docs.github.com/en/copilot/reference/ai-models/supported-models) says Student and Free users only get models through auto selection. My [Copilot Student guide](post:github-copilot-student-free-setup-and-tips) covers what that plan is good for.

## What a clip costs in the API

There is no separate fee for a video read. You pay for the frames and audio the model processes. The guide gives one worked example: four frames at 768 by 432 use about 1,616 image tokens before compression. That is about 404 tokens per frame. Audio is billed at 1,200 tokens per minute.

I used those figures and the $8 rate to work out some rough cases at one frame per second:

| Video read | Frames | Frame cost before compression |
|---|---|---|
| 1 minute | 60 | about $0.19 |
| 10 minutes | 600 | about $1.94 |
| 1 hour, in separate short requests | 3,600 | about $11.64 |

This is my arithmetic, not a measured bill. Compression can lower it when frames are similar, and the model may choose to read far fewer frames. Audio adds about one cent per minute. Your prompt and the model's answer cost extra, with output at $40 per million tokens.

Watch one limit. Above 272,000 input tokens, the long-context rate applies to the entire request, and input doubles to $16 per million. Ten minutes at one frame per second is about 242,000 tokens before compression, so it sits just under that line.

## The basic call

This follows the pattern in OpenAI's guide. I have not run it. Upload the clip first with the Files API, using the purpose `user_data`, then pass its ID.

```python
from openai import OpenAI

client = OpenAI()

response = client.responses.create(
    model="gpt-6.3-astra",
    tools=[{"type": "video_read", "execution": "server"}],
    input=[{
        "role": "user",
        "content": [
            {
                "type": "input_video_reference",
                "execution": "server",
                "file_id": "file-abc123",
            },
            {
                "type": "input_text",
                "text": "When does a person enter the doorway? Give timestamps.",
            },
        ],
    }],
)
print(response.output_text)
```

Set `execution` to `client` on both the tool and the video reference if the original file should stay on your own storage. Your app then sends only the frames and audio the model asks for. Those frames still go to OpenAI, so this does not remove the need for permission to share the footage.

## Does it fit camera analytics?

For live counting, line crossing or intrusion alerts, I would keep a detector and a tracker. At the rate above, one camera sampled at one frame per second all day comes to roughly $279 before compression. One frame per second is also too slow for many tracking jobs, as I explain in [how many frames per second analytics needs](post:how-many-fps-does-analytics-need).

It looks more useful after the event:

- **Reviewing alerts.** Send the few seconds around an alert and ask what happened.
- **Searching a recording.** Ask for a moment, then check the timestamp yourself.
- **Sorting test footage.** Find clips with rain, glare or crowding before you label them.

Short events are the risk. In OpenAI's own tennis demo, the first bounce falls between two sampled frames. The release notes also warn that analysis can be incomplete or inaccurate, and tell you to check details against the recording.

If you want boxes from a text prompt instead of an answer in words, that is a different tool. See [what Ultralytics VLM offers](post:ultralytics-vlm-zero-shot-detection-what-you-get). If your footage shows people, read [privacy and ethics in camera analytics](post:privacy-and-ethics-camera-analytics) before you upload any of it.

## What to do now

1. Pick five short clips where you already know the answer.
2. Ask the same question for each and compare the timestamps with the real ones.
3. Look at the returned `video_read` calls to see which ranges and frame rates were used.
4. Check token usage on those clips before you estimate a monthly cost.

## What is still unclear

- How accurate it is on fixed, low-light or crowded camera views. I found no independent tests yet.
- How much compression saves on near-static footage.
- When every eligible account will have it. OpenAI describes the rollout as staged.

Plans and prices can differ by country and change quickly, so confirm them on the official pages before you pay.
