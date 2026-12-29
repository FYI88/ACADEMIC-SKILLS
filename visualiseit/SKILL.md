---
name: visualiseit
description: Turn course notes, TDs, exams and professor corrections into picture-first LaTeX revision PDFs — graphs, diagrams, decision trees, annotated formulas — with almost no reading. Use for visual study sheets, illustrated worked solutions, CC blancs, ELI10 explanations of how and why to choose a formula, in any academic subject. French by default.
---

# visualiseit

The student has little time and hates reading. **The picture carries the explanation; text only labels it.** Default to French, A4 PDF + editable LaTeX. For a quick chat question, give one small visual or worked example inline instead.

## Files

- `assets/visualiseit.sty` — the look and every macro. `assets/visualiseit.tex` — starter page. `assets/gallery.tex` — every visual, compiled.
- `references/visual-catalog.md` — question → visual lookup with copyable TikZ/PGFPlots code. **Read it before planning.**
- `references/examples/` — the quality bar: `example-optical-fibres.tex` (16 pages), `example-waveguides.tex` (6 pages), `sampling/` (pictogram canvases). Open at least one before writing.
- `scripts/check_density.py` — flags pages that are text-heavy.

## 1. Read the source

- Map every exercise and subquestion to its source. Render pages where extraction garbles indices, signs, units or figures. Keep the professor's notation and numbering.
- Note what is given, what is sought, and the keyword that tells the student which method applies.
- Fiche → group by the question each method answers. TD → keep problem order. CC blanc → match difficulty and duration, keep the correction separate.

## 2. Storyboard before any LaTeX

Write a short plan: one line per page = `title question | visual 1 | visual 2 | result`. Choose visuals from `visual-catalog.md` by the question the student asks. Each page answers ONE question (`\pg{KICKER}{Question concrète ?}`).

Cover the 10 teaching questions **as visual slots, not paragraphs**:

| Question | Slot |
|---|---|
| What is asked? | page title as a question + `\hig{}` on the given data |
| What is physically / logically happening? | mechanism drawing (cross-section, rays, flow, layers, trace) |
| Which keywords identify it? | trigger table `Indice → premier calcul` (once per chapter) |
| Which formula? | decision tree, or `\go` |
| Why does it apply? | the condition drawn: `\band`, threshold axis, lattice region |
| What is each variable? | `\ann{}{}` annotated formula |
| How to substitute? | display math: symbolic → rearranged → units → numbers → `\hi{result}` |
| How to verify? | `\fin{}` panel with an inverse check, or a key point on a graph |
| Which mistakes? | `\trap{wrong}{right}` |
| How to recognise it in an exam? | `\recall{question}{answer}` or a final recap page |

## 3. Text budget (hard rules)

- **≥ 2 visuals per page.** Tables count; `\go` alone does not.
- **`\go` at most once per page**, never the only visual. It is a signpost, not an explanation.
- **≤ 2 short sentences (≤ 15 words each) between two visuals.** Prefer `\beside{visual}{2–3 short lines}`.
- **If an explanation exceeds 3 lines, draw it** (graph, before/after, table, arrows) instead.
- Labels go on the drawing at their point of use. Define a symbol once, on the picture.
- No introductions, no recaps of what was just shown, no fixed headings that add nothing.
- Inside tables, show values with mini-visuals (`\mbar`, `\mdelta`, `\mspark`, …) rather than words.

## 4. Typeset

- Copy `assets/visualiseit.sty` and `assets/visualiseit.tex` into the task folder. Set `\vishead{LEFT}{RIGHT}{FOOTER}`. Keep A4, 11 pt Latin Modern, 28 pt titles, thin rules, booktabs, white paper, black linework.
- Colour = fills only: `yellowmark` result/decision, `givenblue` given data and graph zones, `traprose` traps, `checkgreen` checks. Use sparingly; every page must read in grayscale.
- Draw original, mathematically accurate figures: compute plotted positions from the data (`\pgfmathsetmacro`, PGFPlots `vis` styles). One idea per visual. Split a crowded page rather than shrinking type.
- Put a running check or trap at the bottom of the page with `\fin{}`.

## 5. Verify

1. Recompute every value independently with unrounded intermediates. Check units, signs, limit cases and alternative readings. If the professor's correction differs, say so briefly in a `\capn{}` and show the assumption.
2. `python scripts/check_density.py sheet.tex` — fix every FAIL by replacing prose with a visual.
3. `pdflatex -interaction=nonstopmode -halt-on-error sheet.tex`; read the log for errors, overfull boxes, missing glyphs.
4. Render every page (`pdftoppm -r 80 -png sheet.pdf p`) and look: labels overlapping, arrows clipped, empty half-pages, text walls. Fix and re-render.
5. Deliver the PDF and the `.tex` + `visualiseit.sty`; no private paths. Report any unresolved limitation.

For a whole course or exam pack, corrigés whose official answers need checking, or a single sendable HTML file, use `visualiseit-pro` on top of this skill: it adds source inventory, a correction audit, a one-command GREEN/RED build (steps 2–4 above in one script) and the bundle.
