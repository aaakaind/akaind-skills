---
name: blender-reference-modeling
description: "Builds a reference-accurate, game-ready 3D model in headless/scripted Blender (bpy) — extract & calibrate orthographic references, block then subdivide, boolean openings, place details on the real surface, verify by 1:1 overlay, export GLB. Use when modeling a car, vehicle, prop, or other hard-surface object from reference images."
---

# Blender reference modeling (headless / scripted)

A pipeline for building a **reference-accurate, game-ready** 3D model in Blender driven entirely by Python (`blender -b --python`), verified against the source images at every step.

## The one rule: measure and verify, never guess

The failure mode is typing proportions in by eye. Don't. **Trace the real outlines out of the reference images, calibrate them to real-world scale, and prove the match by compositing a render over the reference at 1:1.** If you can't overlay it on the picture, you're guessing. Iterate the overlay until the silhouette registers, *then* detail.

## Phase 0 — Environment (headless Blender)

- No GUI needed. Get a portable build: download `blender-<ver>-linux-x64.tar.xz` from `download.blender.org`, `tar -xf`, run `./blender --version`. If a shared lib is missing, `apt-get install` it.
- Render with **Cycles on CPU** (Eevee-Next needs a GPU/display and won't run headless). Smoke-test: clear scene → add a monkey + light + camera → `sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.use_denoising=True; sc.cycles.device='CPU'` → render a small PNG. Confirm it writes before building anything.
- Run every build as `blender -b --factory-startup -noaudio --python build.py`. Keep the model logic in an importable `.py` you `importlib.reload` so iterations are cheap. Wrap long shells in a generous timeout (renders are seconds–minutes each on CPU).
- Put deliverables under the outputs dir and deliver with the file tool; keep scratch renders in a working dir.

## Phase 1 — Extract & calibrate the references

Stop and get numbers out of the images before modeling.

1. **Crop** the sheet into clean single views (side, top, front, rear). Side and top are the orthographic blueprints; the 3/4 views are for judging, not tracing.
2. **Silhouette mask** per view (PIL + numpy + scipy): threshold on luminance to separate the object from the background (sample real pixels first to pick the threshold — beware the ground shadow, which is often darker than the body), then keep the largest connected component (`scipy.ndimage.label`) and fill holes. This kills captions and stray marks.
3. **Trace the curves you need** from the masks:
   - side → top silhouette `z_top(x)` (roofline) and, with wheels removed, the lower/rocker line;
   - top → plan half-width `W(x)` (the coke-bottle);
   - detect round features (wheels/rims) as near-circular blobs to fix wheel centres, radius, and the ground line;
   - trace sub-regions the same way (e.g. the glass DLO from the side view) when you'll need them later.
4. **Calibrate to metres.** Pick one real dimension (e.g. overall length = 4.5 m, or a known wheelbase) → px→m scale. Set ground at the tyre-contact row, centre the origin. Resample the traced curves onto a common grid and save to JSON. Print a table of key stations and sanity-check (wheelbase, overhangs, roof height) against what you see.
5. **Save a debug overlay**: draw the detected outline back onto the image and look at it. If the trace is wrong, everything downstream is wrong.

## Phase 2 — Block, then subdivide (quads + creases)

Model a coarse control cage from the measured curves, then smooth with **Subdivision Surface (Catmull-Clark)**. "Blocks then curved surfaces."

Topology rules (they decide whether it reads as a real surface):
- **All quads** in the smooth body. N-gons and tris redirect loops and shade unpredictably — keep them out of curved areas; if unavoidable, bury them in flat, low-curvature zones.
- **Feature lines are creases or support loops, not soft edges.** A single unsupported edge on a curved panel "looks melted." Give every hard line (sill, shoulder/beltline, roof edge, spine) a crease or a pair of close support loops. In bpy 4.x, edge creases live in an attribute:
  ```python
  cr = me.attributes.get('crease_edge') or me.attributes.new('crease_edge','FLOAT','EDGE')
  cr.data[edge.index].value = 0.9   # 0..1; ~1 is razor-sharp
  # and on the modifier: sub.use_creases = True
  ```
  Crease the longitudinal chines so they run as clean lines, and add lateral (ring) creases for cross-lines like the windshield header/cowl.
- **Density follows curvature.** Concentrate stations around tight radii (nose, tail, arches); keep big flat panels (doors, roof, deck) sparse. Before adding a loop ask "does this support a visible feature?"
- **Panel gaps break the flow** — real metal separates at seams. Model shut lines as a thin recessed channel (two close loops, faces pushed in) or thin dark inset strips, not as continuous smooth surface.
- **Levels:** `sub.levels` (viewport) and `sub.render_levels` low while iterating (1), raise (2) for the final. Higher = exponentially more polys; game-ready wants the lowest level that holds the form.
- **Caps:** a triangle-fan cap on a lofted end **pinches** under subdivision. Leave the nose/tail loops **open**, apply the subdivision, then fill the flat end with an n-gon (`bmesh.ops.holes_fill`). Blunt/Kamm ends look right this way.
- Always **test-subdivide and look** for bulging/pinching around corners before moving on.

Model the right half and add a **Mirror** modifier (merge on the centreline). For radially symmetric parts (rims), build one segment and **array/rotate** it.

## Phase 3 — Openings via boolean, then fix shading

- Cut wheel arches / vents with a **Boolean (EXACT solver)** — but only on **clean** geometry, and **after** baking Mirror + Subdivision (apply them first). Booleans on messy meshes spray tris/n-gons.
- After the cut, restore crisp-but-smooth shading: a small-width **Bevel** (limit method = ANGLE) on the new hard edges + a **Weighted Normal** modifier (face-area). Apply.

## Phase 4 — Place details on the REAL surface (don't float them)

Every add-on part (lights, louvres, mirrors, splitter, badges) must sit **on the finished body surface**, not on an analytic guess. After the body mesh is final:
- **Ray-cast onto it** to find the surface point and local slope, and build the detail there:
  ```python
  hit, loc, nrm, idx = body.ray_cast(Vector((x, y, 3.0)), Vector((0,0,-1)))  # from above
  ```
  Cast a few nearby points to get pitch/roll and orient the part to lie in the surface.
- **Verify it doesn't poke through:** for each part, compute `max(vertex.z - surface_z(vertex.xy))` and keep it ≤ a couple of mm. If it pokes, sink it.
- **Recessed panels (engine covers, grilles) are cut in, not stacked on.** Delete the skin faces inside the rectangle, then add a **conforming grid patch** that follows the sampled surface, offset downward, with a thin painted rim wall and sunken louvres. A flat box laid on a curved deck reads as a sticker.

## Phase 5 — Materials

- **Deep gloss black** (the classic pitfall: it renders silver). Base colour near-black, **metallic 0**, moderate roughness, **clearcoat 1** with low coat roughness. The "black" comes from a **darker environment + lower exposure**, not from the shader. Use the **Standard** view transform (AgX/Filmic lift and desaturate blacks) with a small negative exposure.
- **Glass, two versions.** For the **GLB**, use an opaque dark tint (or low-alpha blend) so it reads correctly in every engine without transmission setup. For **offline hero renders**, swap to a real transmissive tint (Transmission 1, IOR ~1.45) so the interior shows through — model a simple interior (tub, seats, dash, wheel) so there's something to see.
- Metals: aluminium rims (metallic 1, rough ~0.3) with a brighter machined lip; steel discs duller; red calipers/lights emissive.

## Phase 6 — Verify against the reference (the part that matters)

1. **1:1 overlay proof.** Render an **orthographic** camera framed to the reference's exact pixels (map image px→world with the Phase-1 scale; set `cam.data.ortho_scale = image_width*scale`), on a transparent film, then composite the render over the reference at ~50% opacity. The silhouette must land on the picture — roofline, glass, nose, tail, wheel positions. This is your objective pass/fail.
2. **3/4 compare sheet.** Render front-3/4 and rear-3/4 with cameras roughly matched to the reference angles and put them **side by side** with the reference crops. Fix what's visibly off (camera angle, feature placement, proportions) and re-render. Repeat until close — don't declare "good enough" from a single flattering angle.
3. Loading the reference images into the `.blend` as **calibrated, render-hidden blueprint planes** (side behind, top under the car) lets a human keep working against them.

## Phase 7 — Export & validate

- Join into a few logical objects; keep separable parts separate where useful (4 named wheels for spin/steer). Report the triangle and vertex counts (game-ready target: tens of thousands, not hundreds).
- Export **GLB (glTF 2.0)**: `export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_normals=True, export_materials='EXPORT'`.
- Offer **LODs** (export again at subdivision level 1 for a lighter mesh).
- **Re-import the GLB** into a fresh scene and render it — proves it's self-contained with all materials before you hand it over.

## bpy gotchas that waste hours

- **Box/detail rotation flings parts to the world origin.** Adding a primitive, scaling it, then setting `obj.rotation_euler` rotates about the *object origin* only if the origin is at the geometry centre — after some ops it isn't, and the part is thrown across the scene. **Bake rotation into the vertices** instead: build the box's 8 corners, apply an Euler matrix, translate to the centre, `from_pydata`. Reliable every time. (Symptom: red/grey blocks floating in mid-air.)
- **`object.location` is (0,0,0) for `from_pydata`/revolved meshes** even though the geometry is elsewhere — so a "floater" check on `location` misses them. Check the **world-space bounding-box centre** instead.
- **Principled BSDF input names vary across versions.** Guard: try `'Coat Weight'` then `'Coat'`, `'Transmission Weight'` then `'Transmission'`, `'Emission Color'` then `'Emission'`. Set with a small helper that probes which key exists.
- **Flush glossy glass mirrors your lights** as ugly white slabs. Set `light.visible_glossy = False` on the softboxes so they illuminate but aren't reflected. Match the reference's soft, even studio (large area lights, a mid-grey gradient world) rather than hard spots.
- **Recalc normals + shade-smooth** after `from_pydata` (`bpy.ops.mesh.normals_make_consistent`; set `polygon.use_smooth` or a smooth-by-angle). Wrong normals read as black patches.
- **Reload your module** (`importlib.reload`) at the top of each build script, and dump timings so you see where a run stalls.

## Quick checklist

- [ ] References cropped, masked, traced, **calibrated to metres**; debug overlay looks right
- [ ] Body is quads; feature lines creased/supported; ends filled (no fan pinch); test-subdivide shows no pinching
- [ ] Arches/vents booleaned (EXACT) on clean baked mesh; bevel + weighted-normal shading
- [ ] Every detail **ray-cast onto the real surface**; no part pokes through; recesses cut in, not stacked
- [ ] Black paint reads black (dark env + Standard view, not metallic); GLB glass opaque, render glass transmissive
- [ ] **Overlay proof** lands on the reference; 3/4 compare sheet close
- [ ] GLB exported (Y-up, apply mods), poly count reported, **re-imported and rendered** to validate; LOD offered