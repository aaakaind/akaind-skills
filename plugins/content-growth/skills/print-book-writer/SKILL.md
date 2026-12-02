---
name: print-book-writer
description: Writes a full nonfiction book, guide, handbook or manual in a natural human voice, fact-checks it with an independent agent, measures its style against human baselines, and typesets a print-ready interior PDF and wrap cover at an exact page count (embedded fonts, recto chapter openers, bleed, spine). Use when someone wants a whole book written and ready for print-on-demand (e.g. KDP or IngramSpark) — "write me a 100-page guide", "turn this into a paperback", "make a print-ready PDF at N pages", "it should not read like AI", "design the cover and spine".
---

# Print Book Writer

Use this when someone wants a whole book written (a guide, handbook, manual or nonfiction title) that should read like a person wrote it and be ready to print at a set page count. The worked example behind this skill is a 100-page regional emergency-preparedness guide (6 x 9 in, ~19,500 words, 14 chapters, worksheets, wrap cover, style dashboard).

## What you deliver

1. The manuscript, as light-markup text files (format below).
2. A print-ready interior PDF at the exact page count asked for, with every font embedded.
3. A full-wrap paperback cover PDF (back, spine, front, with bleed) and a front-only version.
4. A writing-structure analysis with graphs — a dashboard or a self-contained HTML page, whichever your environment can publish.
5. A short list of the fact-check corrections you applied.

## Ground rules

- **Never pad to hit a page count.** If a big edition (250 to 2,000 pages) can't be written in one session, write the core edition fully and publish an expansion plan: what each edition adds, words needed, volumes. Print-on-demand paperbacks top out around 800 pages, so larger editions become boxed sets.
- **No invented experience.** Don't give the author personal anecdotes, testimonials or quotes they never said. Use real, documented events with verified figures, and frame scenarios as scenarios ("Picture a Tuesday in February..."). First-person opinions are fine; first-person biography isn't.
- **Current facts get looked up**, and safety-critical numbers (doses, thresholds, distances, phone numbers, frequencies) come from official sources, cited in a sources appendix.
- **Medical, legal and financial content** follows official guidance, says "take a course" or "talk to a professional" where that's the honest answer, and never gives dosing beyond the label.
- **Be honest about the style analysis.** Style measurements show the writing has human rhythm and habits. They can't prove authorship, and neither can AI detectors. If the person is publishing through a print-on-demand service (e.g. Amazon KDP, IngramSpark), tell them to check its AI-disclosure rules.
- **Earlier drafts with errors:** if a previous draft contained wrong or unsafe numbers, tell the person plainly to discard it.

## Step 1: Scope

Settle these from the request, or ask if they're genuinely open: the audience and region (this sets spelling and units, e.g. British or Canadian spelling and metric outside the US), the trim size (6 x 9 in by default), the page target, the imprint or author name, and the tone (calm and practical beats alarmist for any safety topic).

Plan words from pages. At 6 x 9 in, with 9.8/13.6 pt Source Serif, recto chapter openers and some worksheet pages, expect about **195 words per page overall**. Dense reference text runs about 300. So 100 pages is roughly 18,000 to 20,000 words.

Outline as parts, then chapters, then H2 sections of about 200 to 350 words. End each chapter with three or four concrete actions (a "before you move on" box).

## Step 2: Research before writing

Run the fact searches in parallel and keep a running list of each fact, its number and its source URL. National, state/provincial and municipal government sites, utilities, and medical society guidelines are good primary sources. Some sites can block automated fetches or time out; use another reputable source instead of stalling. For anything after your knowledge cutoff, search.

## Step 3: Write in a human voice

**Voice.** Second person, with occasional first-person opinion. Concrete, local detail. Real events with real numbers. A dry aside now and then. Idioms people actually use. Mix the register: plain instructions and warm, explanatory passages.

**Rhythm targets for running prose.** These are measured ranges from human writing (see Step 5):

| Measure | Aim for |
|---|---|
| Average sentence length | 15 to 20 words |
| Sentences of 6 words or fewer | 8 to 15% |
| Sentences of 30 words or more | 8 to 18% |
| Questions | 2.5 to 4 per 100 sentences |
| Contractions | 5 to 18 per 1,000 words |
| Semicolons | 1 to 7 per 1,000 words |
| Em dashes | 0.5 to 4 per 1,000 words (don't ban them; zero is its own tell) |
| Colons | under about 5 per 1,000 words |
| Share of sentences starting with the 5 most common first words | 0.23 to 0.27 |

The exception is safety instructions. Keep those short and spelled out ("Do not", "cannot"), the way published safety guidance reads.

**Choppiness is the most common machine tell.** Never run three very short sentences in a row in narrative text. Punchy one-liners are good, but ration them.

**Banned words:** delve, crucial, robust, comprehensive, leverage, navigate, landscape, tapestry, moreover, furthermore, additionally, ultimately, seamless, vital, pivotal, foster, holistic, realm, intricate, meticulous, paramount, unwavering, embark, elevate, empower, streamline, notably, utilize, optimal, testament, myriad, plethora, nuanced, multifaceted, underscore.

**Banned phrases:** "it's important to note", "in today's world", "plays a crucial role", "it's not just X, it's Y", "here's the thing", "in conclusion", "game-changer", "when it comes to".

**Structural tells to avoid:** ALL-CAPS labels, "LABEL:" lines, bold everywhere, bullets standing in for prose, a heading every 100 words, every section ending on an aphorism, and rule-of-three lists everywhere. Use lists only for real checklists and steps.

**Manuscript markup** (one file per part; the typesetter parses it):

```
@copyright ... @endcopyright         copyright page block
@part One | Title | dek               part divider page (accent colour per part)
@chapter 3 | Title | dek             chapter opener (0 = introduction, - = afterword)
## Section / ### Subsection           numbered in mono as 3.1, 3.2 ...
> **Label.** text                    tinted sidebar
>! **Label.** text                   caution box
- item / 1. item / [ ] item          bullets, steps, checkboxes
| a | b |                            table (first row is the header)
@todo  (lines until blank line)      chapter-end action box
@backmatter Title | dek  @appendix A | Title | dek
@field Label  @lines N  @blanktable A | B | C ; rows=8  @contacts  @quickref  @notes
```

## Step 4: Independent fact-check

Once the draft is done, launch a general-purpose agent that did not write it. Give it the manuscript paths and a priority list of every actionable claim: numbers, dates, thresholds, laws, phone numbers, frequencies, routes, historical figures, and medical steps. Ask for only the wrong, outdated, unsafe or unsupported claims, each with the exact quoted text, corrected wording and a source URL, plus anything it couldn't verify. Apply every fix, then grep the built PDF's text (`pdftotext`) to confirm each correction landed.

Representative catches from the worked example: a radio service shut down after the model's training cutoff, tourniquet wording that contradicted itself, a highway's wrong direction, a vehicle ice-thickness figure from the wrong body, and understated toilet-tank volumes.

## Step 5: Measure the writing, then revise

**Baselines.**
- Brown Corpus, category E (skills and hobbies, how-to prose) and category F (popular lore). If NLTK's downloader fails (it can refuse proxied fetches), fetch `packages/corpora/brown.zip` directly from the `gh-pages` branch of the public `nltk/nltk_data` repository with curl. Files are `word/tag` tokens, one sentence per line, with a blank line between paragraphs.
- `textstat` needs cmudict. Fetch `packages/corpora/cmudict.zip` the same way into `~/nltk_data/corpora/` and unzip it there.
- A modern human and AI pair: the `reddit_eli5.jsonl` file from the public HC3 dataset (`Hello-SimpleAI/HC3` on Hugging Face). Compare `human_answers` with `chatgpt_answers`. Text is space-tokenized, so detokenize it (`n't`, `'s`, the space before punctuation). Sample answers of 60+ words, about 60,000 words per side, with a fixed seed.
- The "before": any earlier draft. Recover the text from its PDF with `pdftotext` if the source is gone.
- Keep each download in its own directory and run the analysis with `python3 -I`.

**Measure running prose only.** Exclude lists, tables and worksheets, because the comparison texts don't have them.

```python
ABBR = ['U.S.','a.m.','p.m.','e.g.','i.e.','St.','Dr.','No.','vs.','etc.']
def split_sentences(t):
    for i,a in enumerate(ABBR): t = t.replace(a, a.replace('.', f'\0{i}'))
    parts = re.split(r'(?<=[.!?])["”’)]?\s+(?=["“‘(]?[A-Z0-9])', t)
    return [re.sub(r'\0\d+', '.', p).strip() for p in parts if p.strip()]
WORD = re.compile(r"[A-Za-z0-9]+(?:['’][A-Za-z]+)*")
# Per text, compute these 14 features:
# mean sentence length; coefficient of variation; rhythm jump (mean |len_i - len_i+1| / mean);
# share <=6 words; share >=30; questions per 100 sentences; semicolons, colons, parentheses,
# em dashes and banned words per 1,000 words; top-5 opener share; contractions per 1,000;
# MATTR with a 500-word window. Also record Flesch and Flesch-Kincaid grade.
# Composite: z-score each feature across all texts, then for each text the RMS distance
# to the mean of the human texts (each human text is measured against the OTHER humans).
# The target: the book's distance falls inside the humans' own spread.
```

In the worked example: final book 0.90; human spread 0.68 to 1.03; ChatGPT 1.27; earlier AI-style draft 1.93.

**Revision passes**, re-measuring after each:
1. Merge choppy runs of short sentences in narrative passages with "and", "because", "but", a semicolon or a colon.
2. Add the questions a reader would actually ask ("How much cash is enough?").
3. Spell out contractions in instructions, caution boxes and lists. Expand some in prose, but read every changed line: a global replace makes text stiff ("it just is not magic") and also hits headings. Revert any that hurt the voice.
4. Add a few semicolons and em dashes where they read naturally.

Keep a snapshot of the first draft's numbers so you can show draft-versus-final.

## Step 6: Typeset with reportlab

**Fonts.** `npm pack @fontsource/source-serif-4 @fontsource/archivo @fontsource/ibm-plex-mono`, then convert the `latin-*-normal.woff` files to TTF with fontTools (`f.flavor=None`; convert CFF to glyf with cu2qu if a font has a `CFF ` table). The Latin subset has no ☐, → or ≈, so draw checkboxes as shapes.

**Embed every font.** Set `rl_config.canvas_basefontname = 'SerifRegular'` and `reportlab.platypus.tables.CellStyle.fontname = 'SerifRegular'`, and give every style a `bulletFontName`. Otherwise an unembedded Helvetica sneaks in and printers reject the file. Check with `pdffonts`: every row must show emb = yes.

**Geometry.** 6 x 9 in trim. Mirrored margins: inside 0.78 in, outside 0.58 in, top and bottom 0.72 in. Use two PageTemplates (`recto` and `verso`) with `autoNextPageTemplate` pointing at each other.

**Text.** Body 9.8/13.6 pt, ragged right, `hyphenationLang='en_US'` (pip install pyphen), `allowWidows=0`, `allowOrphans=0`. No indent on a paragraph after a heading; 13 pt first-line indent otherwise. Headings get `keepWithNext`.

**Chapters start on a recto:**
```python
class RectoFiller(Flowable):        # place right after a PageBreak
    def __init__(s, doc): Flowable.__init__(s); s.doc = doc
    def wrap(s, aW, aH): s._h = aH if s.doc.page % 2 == 0 else 0; return (aW, s._h)
    def draw(s): ...                 # if s._h: flag this page 'blank' (no running head or folio)
```

**Full-page flowables** (title page, part pages, notes pages) return a fixed height of `TEXT_H - 1`. Never use `aH - 1`: on a nearly full frame it goes negative, "fits", and draws at the bottom of the wrong page.

**Zero-height state markers** (current chapter for the running head, page flags, PDF outline entries) go AFTER the opener or full-page flowable. A marker placed after a filler lands on the blank page.

**Running heads and folios.** Draw running heads in `onPageEnd` (book title on versos, chapter title on rectos) and skip them on openers and blank pages. Put folios in the outer bottom corner.

**Contents and bookmarks.** Use `TableOfContents` with `afterFlowable` → `notify('TOCEntry', ...)` and `multiBuild`. Add PDF bookmarks with `bookmarkPage` and `addOutlineEntry`; the first entry must be level 0.

**Hitting the exact page count.** Build with zero notes pages. If the count is over, adjust the leading by 0.1 to 0.2 pt (or trim). If it's under, add dot-grid notes pages at the end until it lands exactly. Keep the total even.

**Look at it.** Render a 40 dpi contact sheet (`pdftoppm` into a PIL grid) and 70 dpi detail strips. Check part pages, openers, tables, caution boxes, worksheets and the last page.

## Step 7: Cover

- Wrap width = 2 × trim width + spine + 2 × 0.125 in bleed. Height = trim height + 0.25 in.
- Spine width: about pages × 0.002252 in on white paper (about 0.0025 in on cream). Check the printer's own calculator.
- Spine text needs roughly 80+ pages.
- Leave a 2 × 1.2 in barcode area at the bottom right of the back cover.
- The back cover gets a hook, a three-line blurb and an "Inside" list.
- Also export a front-only PDF at trim size.

## Step 8: Analysis report with graphs

If your environment has a dashboard or artifact publisher, use it and follow its instructions; otherwise build one self-contained HTML page with inline data. Keep the datasets as JSON:

- `style_profiles`: one row per text, with every feature and its distance to human writing.
- `sentence_rhythm`: the first 50 sentence lengths for the book, a human text and the old draft.
- `chapters`: words, sections, words per section, average sentence, grade, pages.
- `page_map`: read from the PDF outline with pypdf.
- `revision_passes`: first draft versus final, plus the human low and high.
- `tell_words`: banned-word hits per text.
- `editions`: the expansion plan, with words per page as a stated assumption.

Charts and tables:
- A distance-to-human dot chart with the human spread shaded.
- Small-multiple sentence-rhythm lines on one shared scale.
- 100% bars of short, medium and long sentences.
- A fingerprint table.
- A draft-versus-final table.
- A page-map bar.
- A chapter table with in-cell bars.
- An editions table.

Add a short section on method and limits (sources, prose-only measurement, not an authorship test, platform disclosure), and a design-direction note.

## Design language (a worked default — replace with the author's own)

Eames-inspired geometry on a brutalist grid:
- **Primary dots:** red `#C8432B`, ochre `#D49B1F`, blue `#2C5D8A`, ink `#1B1A18`, paper `#EFE9DD`, olive `#5E6B3A` for back matter. One accent colour per part.
- **Type:** heavy grotesk display (Archivo Black), monospace labels and folios (IBM Plex Mono), serif body (Source Serif 4).
- **Pages:** a big dot behind the chapter number on openers; a giant part word with the chapter index on part pages; numbered sections in mono.
- **Front matter:** a frontispiece that encodes a real idea (72 dots = 72 hours).

Whatever the palette, include a short design-trend note. For the worked example (a preparedness title): Falling out: the "tactical prepper" or HUD look (camouflage, stencil type, red alert tickers, scan lines), because it reads as fear marketing and dates fast. Emerging: calm civic-information design (mid-century public-service geometry, open grids, white space), which reads as trustworthy and giftable and reaches early adopters.

## Hand-over

Send the interior PDF and the cover PDF as files. In the reply:
- One line on what the dashboard shows.
- The headline style result: the book's distance against the human spread.
- The corrections applied.
- Which earlier files to discard, if any.
- One next step, for example writing the next edition chapter by chapter.
- A Sources list.

## Pitfalls

- Writing first and checking facts later: research first, and fact-check again with a separate agent anyway.
- Treating list items as sentences when comparing style: this inflates the short-sentence share. Measure prose only.
- Brown Corpus prose is from 1961 and runs longer and more formal than today's writing. Always pair it with a modern human baseline.
- Global find-and-replace on contractions: review every changed line.
- The `>!` caution box and list lines need their own contraction handling, because instructions read better spelled out.
- Tables in the default font, and bullets in Helvetica: both break embedding.
- A page-count promise in the title of an edition you haven't written: don't make one.