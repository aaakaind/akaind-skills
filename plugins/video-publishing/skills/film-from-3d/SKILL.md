---
name: film-from-3d
description: "Turn a browser 3D scene — a three.js product model, building twin, simulation or prototype — into an edited film: plan a shot list, add a deterministic capture harness, preview framing, render clips frame by frame, and cut 9:16 and 16:9 versions. Ships a working render script. Use when asked for a video, reel, trailer, flythrough or turntable of something built in three.js or WebGL."
---

# Film from a 3D scene

The model already exists. This turns it into footage without screen recording, so there are no dropped frames, no cursor, and shot 7 can be redone without touching the other eleven.

Works well on the output of `product-twin-builder`, `prototype-twin-builder` and `bim-twin-builder` (pack: `digital-twins`).

## 1. Decide what the film claims

One sentence: "This house stays warm in a power cut." Every shot supports it or goes. On-screen text follows the same rule as any other claim: it must be true, and traceable to the model or a source. **A simulation is a simulation; label it.**

## 2. Shot list

Eight to sixteen shots, 4–6 seconds each. A reliable order:

1. **Cold open:** the most striking frame, no title
2. Orbit of the whole thing
3. Something comes apart: exploded view, section cut, layers lifting
4. Human-scale walk or hand-height view
5. Close detail
6. The hidden system: wiring, airflow, load path
7. The test or the failure
8. A quiet final frame that holds

Give each camera move one job. An orbit that also zooms and tilts reads as a screensaver.

## 3. Add the capture harness

Build a self-contained copy of the page, with libraries inlined and the live loop off, that exposes:

```js
window.__film = {
  async setup() { /* load everything, stop requestAnimationFrame */ },
  shots: [{ name: 'orbit', frames: 150 }],            // 30 fps, so 5 s
  init(name) { /* reset camera, time, materials, visibility */ },
  frame(i, quality) {                                  // draw frame i
    /* pose from i only; step any simulation by a fixed 1/30 s */
    renderer.render(scene, camera);
    return renderer.domElement.toDataURL('image/jpeg', quality);
  },
};
```

- **Reset everything in `init`.** A part hidden in shot 3 and still missing in shot 9 is the classic bug.
- Read the canvas right after rendering, in the same call. Later, the buffer may already be cleared.
- Physics can't jump to frame 90. For a simulated shot, have `frame(i)` step from the last frame drawn up to `i`; the preview then works too.
- Render square, and keep the subject inside both the central 9:16 column and the central 16:9 band. One master then crops to both.
- When geometry moves, update shadows every frame. When it doesn't, turn shadow updates off for speed.

## 4. Preview, then render

```bash
node scripts/render_film.js film.html out/ --preview --size 720
node scripts/render_film.js film.html out/ --gpu
node scripts/render_film.js film.html out/ --gpu --shots walk,section
```

The preview writes the first, middle and last frame of every shot. Look at all of them, cropped to both shapes, before rendering. Clips that already exist are skipped: **delete a clip to redo it.**

**The script prints the WebGL renderer. Read that line.** `SwiftShader` or `llvmpipe` means the CPU is drawing, and a heavy scene can take many seconds a frame. Move the render to a machine with a graphics card, or pass `--channel msedge` or `--channel chrome` to use its installed browser. If the render has to run on someone else's computer, give them one command and tell them plainly it hasn't been tested on their machine.

The page is loaded offline. If something is missing, it was coming from a CDN: inline it.

## 5. Edit

- Cut to the beat of the music, and choose the music before cutting.
- Shorten every shot until it feels slightly too short. Reels want 1–2 seconds a shot; a one-minute film can hold for 3–4.
- Crop from the square master: `crop=ih*9/16:ih` for vertical, `crop=iw:iw*9/16` for wide.
- Label only what the viewer can't work out. Keep each label up long enough to read twice.
- End on the claim or the next step, held for at least two seconds.

## 6. Before delivering

- [ ] Every clip's frame count matches the shot list
- [ ] No part is missing, floating or passing through another, in any shot
- [ ] Both crops watched all the way through; the subject never leaves the frame
- [ ] Every number on screen matches the model today, not last week
- [ ] Simulated results labelled as simulated
- [ ] Music licence recorded

Report where the clips and the masters are, which renderer drew them, and any shot you would redo.
