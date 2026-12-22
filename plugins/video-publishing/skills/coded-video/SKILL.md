---
name: coded-video
description: "Make a narrated short film entirely in code — an HTML canvas animation driven by a narration timeline, local open-source speech, a synthesized score, burned-in captions, and frame-exact 16:9 and 9:16 MP4s. Ships a working starter, narration, caption and render scripts. Use when asked for a coded animation, a narrated explainer or story short, a kinetic-type video, or a video made without generated footage."
---

# Coded video

A 30-second to 3-minute film where every pixel is drawn by code and every cut lands on a word. The narration comes first; the picture is timed to it.

For a late-80s anime look, load `retro-ova-style` too. It owns the look; this skill owns the pipeline.

## Rules

1. **The picture is code.** Don't call silicon intelligence (SI) image or video generators for this format. "Make the video" means render the animation.
2. **Speech is local and open source by default** (Kokoro). Use a cloud voice only if asked, and never clone a real person's voice without their permission.
3. **`render(t)` is a pure function of time.** No `Math.random`, no clock, no state carried between frames. Otherwise the preview and the render are two different films.
4. **Use the real logo file.** If you don't have it, ask. Never redraw one from memory.
5. **Credits say only what is true.** If anything on screen was generated, the credit can't say "100% coded".
6. **Check the facts in the script before rendering.** Fixing a sentence afterwards means a new voice take, new timing and two new renders.

## Pipeline

```
script.json ─► narrate.py ─► narration.wav + timeline.json ─┬─► render.js ×2 ─► 16:9, 9:16
                                                            ├─► score ─► mix.wav
                                                            └─► captions.py ─► .srt .vtt chapters
```

Setup: `pip install kokoro-onnx soundfile`, Playwright with Chromium, and ffmpeg. Download `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) releases page into `models/`. Its README gives the current links and licences.

### 1. Script

Start from [`assets/script.example.json`](assets/script.example.json).

- `text` is the caption. `say` is what the voice reads; use it to spell out numbers and abbreviations.
- `cue` names a moment, such as `"lamp"`. The animation keys off that name, so it survives every rewrite.
- `pause_after` overrides the gap after a line. Silence before a reveal is worth more than an effect.
- Plan on 120–130 words a minute. Keep each line to one or two short sentences, so captions stay within two rows.
- Read it aloud. It should sound like someone telling a friend, not presenting.

### 2. Narration

```bash
python scripts/narrate.py script.json --models models --out out
```

It prints the phonemes for every line. **Read them for names and jargon.** Fix a wrong one with `"ipa_fix": [["wrong", "right"]]`. Respelling a word with hyphens tends to stress every syllable.

**Keep the voice dry.** No echo or reverb on narration. A gentle high-pass near 70 Hz and light saturation are plenty. If a second character needs to sound like a machine, treat only that voice.

### 3. Picture

Copy [`assets/starter.html`](assets/starter.html) and replace the block marked *your scenes*. It already handles the title, chapter cards, captions, final freeze, end card, tape finish and both layouts.

- Hold each drawing for two frames, `Math.floor(t * 12) / 12`, for a hand-drawn feel. Keep camera moves on every frame.
- Drive reveals with `since('cue', t)`, never with a typed-in time.
- Drive mouths, waveforms and pulses from `TL.env.<voice>[frame]`, the loudness of that voice.
- **Compose 9:16 on purpose.** Either draw each scene for both shapes, or crop with a focus point chosen per shot. A centre crop loses whatever the shot was about.
- If you embed fonts, load them from local files and add them to `window.__ready`.

### 4. Check stills before a full render

```bash
node scripts/render.js film.html out/timeline.json out/still --stills 1,4.7,9,14
node scripts/render.js film.html out/timeline.json out/still --stills 1,4.7,9,14 --layout 9x16
```

Take one per shot, plus the frame just after each cue. Look at every one, in both layouts.

### 5. Score

Write it in code against the same timeline: a pad that changes chord at each chapter, a hit on each card, a swell into the main reveal, silence just before it. Lower the music by about half under speech, with a fast attack and slow release. Any room sound goes on the music, not the voice. Aim for −14 LUFS and peaks at or below −1 dBFS.

### 6. Render and caption

```bash
node scripts/render.js film.html out/timeline.json out/film-16x9.mp4 --audio out/mix.wav
node scripts/render.js film.html out/timeline.json out/film-9x16.mp4 --audio out/mix.wav --layout 9x16
python scripts/captions.py out/timeline.json --name out/film
```

Without a score, pass `out/narration.wav` as the audio. Rendering is slower than real time, so run long films in the background and read the log.

Film grain is expensive to encode. If a copy has to fit a size limit, do a two-pass encode at 720p with light denoising (`hqdn3d`), and keep the 1080p masters.

## Before delivering

- [ ] Frame count is `ceil(duration × 24)`, and `ffprobe` shows both a video and an audio stream
- [ ] Stills checked for every shot in both layouts: nothing clipped, captions clear of on-screen text
- [ ] The final mix transcribed with a speech-to-text tool and compared with the script
- [ ] Loudness measured on the finished file, not on the mix before encoding
- [ ] Watched once with the sound off, and heard once without the picture
- [ ] Credits true; licences noted for the voice, fonts and any samples

Deliver both MP4s, the `.srt` and `.vtt`, and the chapter list. Uploading is a separate step, with its own approval: see `youtube-batch-publish`.

## Known snags

- A 3D shape that spins constantly can't be read. Hold a three-quarter angle and sway it gently.
- Hair, rope and foliage drawn as one mass read as a hood. Outline the strands and add a rim highlight to each.
- Chromium builds without proprietary codecs can't play AAC. For a playable web version, embed MP3.
- `pkill -f render` can match, and kill, the shell you're typing in. Stop jobs by process ID.
