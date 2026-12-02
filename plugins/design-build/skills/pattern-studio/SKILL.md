---
name: pattern-studio
description: "Drafts garment sewing patterns as code and grades them S–XL with French point grading (fixed point 0, distance and angle per size), runs fit checks (sleeve cap ease, matching seam lengths, graded totals), then outputs 1:1 tiled Letter/A4 PDFs, A0 copy-shop PDFs, SVG/DXF laser or plotter cut files, nested grading sheets, grade-rule books and CSVs. Use when asked for clothing patterns, pattern pieces, grading, a size range, cut files or printable sewing patterns."
---

# Pattern Studio

Use when someone asks for clothing patterns, pattern pieces, grading, size ranges, cut files or printable patterns for a garment. If the person has a house visual language for sheets and boards, apply it to every cover, key and board.

Work in inches (give cm in CSVs). Base size M. Sizes S, M, L, XL. (Swap units and base size if the person works otherwise; keep one convention per project.)

## 1. Data model (one source of truth)

Keep every garment in one Python file (`pieces.py`). Each piece:

```python
dict(tag="A", name="Front", cut="Cut 2 (pair)", hem=1.25,
     pts=[[x,y], ...],            # STITCH line corners, inches, y DOWN, drafting order
     notch=[[x,y,dx,dy], ...],    # point on an edge + inward direction
     inner=[[x1,y1,x2,y2], ...],  # placement / pocket / pleat / quilt lines
     dots=[[x,y], ...],           # snaps, buttons, buttonholes
     fold=[x1,y1,x2,y2],          # place-on-fold edge (no SA there)
     grain=[x, y_top, y_bottom],  # vertical grainline
     sa=0)                        # optional: no allowance (bindings, knits)
```

Knit-to-shape pieces: flag the garment `knit: True` (no seam allowance).

## 2. Drafting conventions

- Lines drawn are stitch lines; seam allowance is added by the generator: 3/8 in seams; hems 1¼ in (outerwear, vest), 1½ in (trouser), ½ in (curved shirt hem); none on fold edges, bias bindings, knit pieces.
- Offset each edge outward by its allowance, intersect neighbours (miter limit ~4× SA, bevel beyond).
- Notation: solid = cut, grey dashed = stitch, dashed = placement, thick dark line = fold, blue double arrow = grain, red tick = notch (one = front, two = back), blue dot = snap/button.
- Base M body: chest 40, waist 34, hip 40, neck 15½, sleeve 25, inseam 32.
- Give each piece finished measurements and ease (e.g. shell +10 in chest to go over a liner and hoodie).

## 3. Mandatory fit checks (run in code before output)

- **Sleeve cap vs armhole**: cap curve length − (front + back [+ yoke] armhole) = target ease: outerwear shell 1–1¼ in, insulated liner ~1 in, shirt ½–¾ in, knit 0–¼ in. If off, refit the cap (keep bicep width, solve cap height by bisection) and restore total sleeve length.
- **Seams that sew together** match in length in every size (side seams, shoulders, yoke, waistband vs waist).
- **Graded totals**: chest/waist/hip grow by the size-chart step (2 in per size) summed over all panels.
- A liner sleeve must be narrower than its shell sleeve.

## 4. French point grading (gradation par points)

Each piece has ONE fixed reference point, **point 0**, which never moves. Every stitch-line corner is a numbered grade point (1, 2, 3 … in drafting order) with a grade rule (dX, dY per size step). For every size, report each point's **distance and angle from point 0**.

- Steps from M: S = −1, L = +1, XL = +2 (linear).
- Angle: 0° = +X = toward the side seam / right; counter-clockwise; 90° = +Y = up toward neck/waist. Report dY positive upward.
- Size chart (in), S/M/L/XL: chest 38/40/42/44, waist 32/34/36/38, hip 38/40/42/44, neck 15/15½/16/16½, sleeve 24½/25/25½/26, inseam 31½/32/32½/33.

Where point 0 sits, and the rule families:

- **Body panel** — point 0 = centre line × chest line. dX by piecewise-linear table across the width: CF/CB 0 → neck point +⅛ → shoulder point +¼ → side seam +½ (per half-panel; 4 panels × ½ = 2 in). dY: above the chest line grow up ¼ in proportionally to distance from it; below, grow down ¼ in proportionally. Shirt backs/yokes split the upper growth (e.g. back 0.15, yoke 0.10).
- **Sleeve** — point 0 = sleeve centre × bicep line. Bicep ±~0.3 per side, cuff ±⅛, cap height +~0.05, length +½ (below bicep, proportional). Tune bicep/cap grade until cap ease is constant across sizes.
- **Trouser** — point 0 = crease (grainline) × crotch line. dX = (x − crease) × k, k ≈ 0.05 above crotch, tapering to hem so hem grows ±⅛; rise +¼ above, inseam +½ below.
- **Band / collar / cuff** — point 0 at centre back (or start); grows in length only (collar stand ±¼ each end; waistband half: 0 at CF, +front-waist grade at side, +half-waist grade at CB).
- **Strip lengthen** (placket, rail facing, hood gusset) — point 0 at top; grows in length to match the edge it sews to.
- **Proportional** (hood side) — scale from point 0 at the front neck.
- **Ungraded** — pockets, flaps, tabs, bindings joined to length, fly parts: same in all sizes.

Rules for marks: pocket boxes move rigidly with the grade at their centre (pocket size fixed); notches stay on their edge at the same edge fraction; snaps that must mate with another garment keep a fixed pitch in every size (e.g. a snap rail that docks into a companion jacket keeps the companion's spacing); buttons may respace proportionally.

## 5. Outputs

Generate with Python (e.g. reportlab for PDF, ezdxf for DXF; `pip install reportlab ezdxf`). Shelf-pack pieces on a 31 in wide strip, largest first.

Per size and garment:
- **Letter and A4 tiled PDFs**, 1:1: page 1 = cover with instructions + assembly map (blank tiles marked SKIP and not printed) + 2 in test square; tiles have grey trim frame, corner crosshairs, tile ID (A1, B2…).
- **A0 copy-shop PDF**: paginate only between shelves so no piece is split; landscape or split long strips (> 31 in) into halves.
- **SVG cut file** (1 unit = 1 in): red `#FF0000` = cut incl. notches, blue `#0000FF` = marks/score — the common red-cut / blue-score convention most laser-cutter software understands; match whatever the person's cutter expects.
- **DXF** in inches, layers CUT, NOTCH, STITCH, MARK, TEXT.

Grading set:
- **Nested sheet** (A0): all sizes overlaid — S blue dashed, M black solid, L ochre dotted, XL red dash-dot — with point 0 (circle + cross, +X/+Y axes) and numbered points.
- **Grade-rule book** (Letter): cover (method, convention, size chart, piece list), one page per graded piece (diagram with all sizes, grade vectors M→XL, table: Pt | dX/size | dY/size | S/M/L/XL distance in · angle°), plus an ungraded-pieces page.
- **CSV**: garment, piece, point, size, x/y from point 0, distance in & cm, angle, dX, dY, rule.
- **Design canvas**: a pattern key board, one sheet per garment drawn to scale (14 px = 1 in), and a grading board showing one piece nested S–XL with its point table.
- README with printing, notation, allowances, cutter notes, changes since last version.

Label files and sheets with garment ID, size and version (v0.1, v0.2 …). Bump the version whenever geometry changes and say what changed.

## 6. Verify before delivering

- Render a few pages (e.g. with `pdftoppm`) and look at them (cover map, one tile, one A0 sheet, one rule-book page).
- Re-open DXFs with ezdxf; confirm entity counts and inch units.
- Report the fit-check numbers (cap ease per size, chest totals) in one line.

## 7. Always tell the person

- Print at 100% and measure the 2 in test square first.
- Toile in M, and in S and XL when graded.
- Laser-test waxed and synthetic fabrics before cutting (scorch/melt).
- What still needs confirming (fabric, knit gauge, mating hardware spacing).
- Deliver one zip with the files plus the source scripts so they can rebuild after changing a measurement.
