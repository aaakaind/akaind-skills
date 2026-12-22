# Video & Publishing

Five [Claude](https://claude.com/claude-code) skills for making films out of code and getting finished work onto YouTube and Google Play — part of the [AKA IND](https://akaind.ca) skills marketplace. MIT-licensed.

Two ideas run through the pack. The picture is drawn by code or rendered from a model you already have, so any frame can be reproduced and any shot redone. And publishing is a separate act: everything stops at private or draft until the owner says yes to that exact version.

| Skill | What it does |
|---|---|
| `coded-video` | A narrated short drawn entirely in code, from script to 16:9 and 9:16 MP4s with captions. Includes a starter film and the narration, caption and render scripts. |
| `film-from-3d` | A browser 3D scene turned into an edited film: shot list, capture harness, preview, frame-by-frame render. |
| `retro-ova-style` | Art direction for the late-80s cel-anime look, in code or in prompts, including how to draw dark skin and textured hair properly. |
| `youtube-batch-publish` | A CSV of finished videos checked, approved once, uploaded private with publish times, then verified. |
| `play-store-upload` | A Git tag becomes a signed draft on Google Play internal testing, with no stored Google key. |

Writing the hooks and captions is the job of [`content-growth`](../content-growth/README.md).

## Install

```
/plugin marketplace add aaakaind/akaind-skills
/plugin install video-publishing@akaind
```

Skills are model-invoked: Claude activates the right one when your request matches its description — e.g. "make a two-minute coded film about this," "turn this three.js model into a reel," "schedule these eight videos," "wire this repo to the Play Store."

## What the scripts need

| Script | Needs |
|---|---|
| `narrate.py` | Python 3.11+, `kokoro-onnx`, `soundfile`, and the Kokoro model files |
| `captions.py` | Python 3.11+ |
| `render.js`, `render_film.js` | Node, Playwright with a Chromium browser, ffmpeg |
| `yt_batch.py` | Python 3.11+; to upload, also `google-api-python-client` and `google-auth-oauthlib` |

## License

MIT — see [LICENSE](../../LICENSE). By AKA IND Technologies Inc., released through AI² Lab.
