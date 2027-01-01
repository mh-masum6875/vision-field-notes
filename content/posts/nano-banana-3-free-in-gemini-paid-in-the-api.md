---
title: "Nano Banana 3: Free in the Gemini App, Paid in the API"
description: "Google released Nano Banana 3 on 8 December 2026. Who gets it free, what the API charges per image, and what developers should check."
category: "AI Tools"
date: 2026-12-08
tags: [news, gemini, nano-banana, image-generation, llm-api]
retired: true
---

You can use Nano Banana 3, Google's new image model, in the Gemini app without paying, if you are 18 or older. Your limits depend on your subscription. The Gemini API is different: `gemini-nano-banana-3` has no free tier, and every image is billed. Google released it on 8 December 2026.

*Last checked 8 December 2026.* The sources are Google's [launch post](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/), the [Gemini app announcement](https://blog.google/innovation-and-ai/products/gemini-app/nano-banana-3-gemini-app/), the API [release notes](https://ai.google.dev/gemini-api/docs/changelog) and the [pricing page](https://ai.google.dev/gemini-api/docs/pricing).

## What you get in the app

Google says the model is rolling out globally. According to the announcements, the Gemini app changes in these ways:

- You can select a single object in a picture and edit it while the rest stays as it was.
- It can make images with transparent backgrounds.
- You can save a custom style from reference images, colours and fonts, then reuse it by name.
- You can create up to four images at once, or up to ten with Google AI Pro or Ultra.

Nano Banana 3 is also listed for Google Search and Gemini Notebook. Google Pics, Docs, Slides and Drive get it for AI Pro, Ultra and AI Pro for Education subscribers.

Google does not publish a number for the free limit in these posts, and a rollout can take time to reach every account. If you are a student, check what your plan includes before you pay for anything. I keep a wider list in [free AI tools for students](post:free-ai-tools-for-students-what-is-actually-free).

## What the API costs

These are the paid rates for image output on Google's pricing page, in US dollars, on 8 December 2026.

| Output size | Standard, per image | Batch, per image |
|---|---|---|
| 1K (default) | $0.0336 | $0.0168 |
| 2K | $0.0504 | $0.0252 |
| 4K | $0.113 | $0.0567 |
| 8K | $0.3402 | $0.1701 |

Input is charged as well, at $1.50 per million tokens on the standard tier, and text or thinking output at $7.50. Treat the per image figure as the main part of the bill, not all of it. Taxes and billing terms can differ by country, so confirm on the official page.

The 1K, 2K and 4K standard prices are the same as those listed for `gemini-nano-banana-2.1`. Moving up does not raise the image rate at those sizes.

If you only want to try prompts, note that AI Studio needs a paid API key or an AI Pro or Ultra subscription for this model. For work that does run free, see [Google's free AI for developers](post:gemini-cli-and-ai-studio-free-for-coding).

## What is new for developers

The release notes list features that matter if you build tools around images:

- **Real transparency.** Set `background` to `transparent` and you get an RGBA PNG. Asking for JPEG at the same time returns a 400 error.
- **Layer splitting.** One call separates an image into three to six PNG layers.
- **Object segmentation.** Objects can be returned on transparent PNGs.
- **Masked editing.** Changes are limited to the white areas of a mask you supply.
- **Layered SVG.** The output has editable text and groups, with a flat PNG preview.
- **Dense maps.** It can be prompted for instance segmentation, depth and surface normal maps.

The [image generation guide](https://ai.google.dev/gemini-api/docs/image-generation) shows the transparent case. It needs the `v1beta` API version:

```python
from google import genai
import base64

client = genai.Client(http_options={"api_version": "v1beta"})

interaction = client.interactions.create(
    model="gemini-nano-banana-3",
    input="A flat icon of a security camera, no shadow, no outline.",
    response_format={"type": "image", "background": "transparent"},
)

with open("icon.png", "wb") as f:
    f.write(base64.b64decode(interaction.output_image.data))
```

I have not run this call. It follows the pattern in Google's guide, with my own prompt.

## Should you switch?

Google's [deprecations page](https://ai.google.dev/gemini-api/docs/deprecations) gives these positions:

- `gemini-3.1-flash-image` has no shutdown date. Its recommended replacement is `gemini-nano-banana-3`.
- `gemini-nano-banana-2.1` has no shutdown date.
- `gemini-2.5-flash-image` shuts down on 15 March 2027. The listed replacement is `gemini-3.1-flash-lite-image`.

So there is no forced move this week. Take a handful of your real prompts, run them on your current model and on the new one, and compare text rendering, edits and cost. Text models changed under people's feet this month too, which I covered in [the Gemini 2.5 rerouting post](post:gemini-2-5-flash-pro-rerouted-what-to-change).

## A note for computer vision work

Segmentation and depth maps from an image model look tempting as free labels. They are not free here, and they are not ground truth. A generative model can produce a clean mask that is slightly wrong. If you try it, check a sample by hand against real labels first. The same caution applies as with [pseudo-labelling with a larger model](post:pseudo-labelling-with-a-larger-model).

Google says every image from the model carries a SynthID watermark and C2PA Content Credentials. If you publish generated images, say that they are generated.

## What is still unclear

- The size of the free limit in the app, and whether every editing feature is open to free users.
- How 4K and 8K are produced. The launch post describes native 1K and 2K with upscaling above that, while the release notes list all four as output sizes.
- How good the segmentation and depth outputs are. I have seen no independent measurements yet.
