---
name: retro-ova-style
description: "Art direction for the late-1980s OVA cel-anime look — inked lines, flat cel shading, gouache city backgrounds, neon nights, worn VHS transfer — with palette values, coded-canvas recipes, prompt blocks for image and video models, and guidance on drawing dark skin and textured hair properly. Use when asked for retro anime, 80s or 90s cel style, VHS anime, a neon night-chase look, or a style guide for either."
---

# Retro OVA style

The look of late-80s direct-to-video anime action: hand-inked cels over painted backgrounds, obsessive machine detail, neon cities, a tired tape transfer. This skill covers the look. For a full narrated film, pair it with `coded-video`.

## Ground rules

- **Original work only.** Borrow the era's technique, never its characters, vehicles, logos or titles. Describe the technique in words instead of naming a film, studio or artist, in prompts too.
- **Decide the cast on purpose.** The house default here is Black leads. Change it in your brief, not by accident.
- **Kanji and kana must be right.** Get any Japanese text checked by someone who reads it. 終 ("the end") on the last frame is the period convention.

## Drawing dark skin and textured hair

Most models and tutorials get this wrong, so be explicit:

- Base tone is a flat, deep brown cel colour. The shadow is **one hard-edged darker shape**, shifted toward red or violet. Never grey it.
- Warm bounce light on the cheekbones; magenta or cyan rim light from the city. The rim light separates the face from a dark background, so there is no reason to lighten the skin.
- Give hair real volume and texture. Draw locs as separate outlined ropes, each with a thin highlight. An afro needs a textured edge, not a smooth circle.
- Check the finished frame against the design sheet. Bloom, grading and tape effects all tend to lift dark tones; correct the grade, not the skin.

## The eight pillars

1. **Line:** thick black ink (`#08070d`) with slight weight variation.
2. **Shading:** flat colour plus one hard shadow tone. Airbrushed highlights only on car paint and glass. Pure-white streaks and four-point glints on chrome.
3. **Palette:** deep indigo, violet and teal grounds, with one saturated hero colour.

   | Use | Hex |
   |---|---|
   | Hero red, and its shadow | `#d61f2c`, `#6e0d1a` |
   | Sodium lamp | `#ffc76b` |
   | Neon magenta, yellow, cyan | `#ff4fb0`, `#ffd23a`, `#5ff0ff` |
   | Rim light, from above and behind | `#ff9ad0`, `#7ff3f0` |

4. **Machines:** panel seams, vents, lug nuts, gauges, door handles. Detail is the genre's love language.
5. **Backgrounds:** visible brushwork in clear depth planes. Hazy skyline, sharp mid-ground towers, viaducts and power lines, then wet asphalt with long reflections. Ruler-straight perspective.
6. **Camera:** low angles, forced perspective, speed lines, a panning background behind an almost still car, silhouette impact frames.
7. **Motion:** 12 drawings a second. Hold poses, smear the wheels, cut hard.
8. **Tape:** grain, glow around lights, 2–3 px red/blue offset, slight weave, scanlines, an occasional tracking band, yellow outlined subtitles.

## Coded version (HTML canvas)

- Quantize time with `Math.floor(t * 12) / 12`. Take all randomness from a seeded function.
- Draw wide looping background layers once, then scroll them. At 1920 px wide, about 40, 130, 260 and 420 px/s works for far, middle, rail and lamps.
- Build a car as inked polygons: clip to the body, then shadow band, highlight, rim band, white streaks, seams.
- Wet road: draw the frame flipped below the ground line at about 0.3 alpha, then dark ripple lines, then the foreground railing on top.
- Tape pass, in this order: shaken frame → offset red and blue copies → bloom → tracking band → scanlines → grain → vignette → on-screen display text.
- Respect `prefers-reduced-motion`: start paused, with no shake and no strobe. **Never flash more than three times in a second**, in video or on the web. Strobing police lights are the usual offender; alternate them slowly or dim them.

## Prompt version (image and video models)

Make a still from **style + shot + character**. Approve it. Then animate that still.

**Style**
> Late-1980s Japanese direct-to-video anime still, hand-painted acetate cels over gouache backgrounds. Thick black ink outlines with slight weight variation, flat cel colour with a single hard-edged shadow tone, airbrushed highlights and pure-white specular streaks on car paint, four-point glints on chrome. Stepped violet-to-magenta night sky, layered skyline with warm windows and pink haze, sodium-orange streetlamps, wet asphalt with long coloured reflections, magenta rim light from above and cyan from behind. Low camera, extreme forced perspective. 35mm grain, glow around lights, VHS softness with slight red/blue bleed. 16:9.

**Character**
> A tall, broad-shouldered Black man in his thirties, deep brown skin painted as flat cel colour with one hard darker shadow shape, shoulder-length locs drawn as separate strands, short beard, cropped leather jacket. Warm bounce light on the cheekbones, magenta and cyan rim light. Natural proportions, skin tone unchanged by the lighting.

**Avoid**
> 3D render, toon-shaded 3D, modern digital anime, thin uniform lines, soft gradients everywhere, photorealism, glossy plastic, lens blur, lightened skin, text, logo, watermark, extra wheels, warped bodywork

**Motion**
> Limited cel animation on twos, slightly steppy. The background pans in a loop while the car holds its screen position with a small bounce. Wheels smear. Short shake on impact, hard cuts. No morphing, no smooth 3D orbit, no change to the design or colours.

**Shots** (add one to the style block)
- *Chase:* side-on at road level, coupe in the right third, pursuers close behind.
- *Mirror:* extreme close-up of the driver's eyes in a rear-view mirror, coloured light crossing the glass.
- *Bridge:* head-on and low, headlight flares, radial speed lines.
- *Tyre:* asphalt-level view up into the wheel arch.
- *Freeze:* the last pose held, warm sepia, heavy grain.

Keep clips to 4–6 seconds, and use one approved image of the car and one of each character as references in every shot. If results drift modern, repeat "acetate cel" and "gouache background" before adding new words. Run every clip through the same final grade, so clips from different tools match.

## Before calling it done

- [ ] Shown as a thumbnail beside a modern anime frame, nobody would mix them up
- [ ] The hero colour is the most saturated thing in the frame
- [ ] Skin and hair match the design sheet after grading
- [ ] No existing character, car, logo or title is recognizable
- [ ] No strobing; captions readable on a phone
