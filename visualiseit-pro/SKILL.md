---
name: visualiseit-pro
description: Audited, sendable exam packs built on visualiseit — inventory mixed PDFs and phone scans, check professor corrections question by question, compile fiches through one red/green build, and ship fiches + QCMs + original documents as one phone-friendly HTML file. Use for a whole course or exam pack, for corrigés of TDs/TPs/CCs whose official answers may be wrong or incomplete, or when the result must be sent as a single file.
---

# visualiseit-pro

Read [`../visualiseit/SKILL.md`](../visualiseit/SKILL.md) first: its look, macros, visual catalog and text budget stay the law. This skill adds what the base leaves to chance — a source **inventory**, a correction **audit**, a **red/green** build, and a single-file **bundle**.

## Files

- `scripts/sources.py` — inventory + extraction of every source PDF (text or scan).
- `scripts/build.py` — one-command checked build: fix, compile, log scan, density, contact sheet.
- `scripts/bundle.py` + `assets/pack.example.json` — the single HTML file.
- `assets/vispro.sty` — corrigé macros (`origside`/`corrside`, verdict chips, `\hyp`, `\rep`) and listings setup. Load after `visualiseit`.
- `references/corrige-mode.md` — page layouts for audited corrections. Read before writing any corrigé.
- `references/latex-pitfalls.md` — read whenever `build.py` goes red.

## 1. Inventory

`python scripts/sources.py <pdf or folder>... --out work/sources` writes `inventory.md`, `text/*.txt` and a JPEG per scanned page in `pages/`.

- Read the text files; render a text page only where extraction garbles indices, signs or figures.
- View **every** scanned page image. Compare printed page and question numbers with what the file holds; record gaps.
- Plan the days: one fiche per day-sized chunk, in order course → TD → TP → past exams.

Done when every source file has an inventory row, every scan page has been viewed, and every gap is written down.

## 2. Audit

For each source that carries answers (corrigé, correction manuscrite, TP corrigé, exam), recompute every answer independently **before** reading the official one, then give it a verdict: **juste / faux / ambigu / manquant**.

- **faux** → official next to corrected, with the trace or counterexample that proves it.
- **ambigu** (contradictory statement, unclear base such as `150` vs `150h`, unclear convention) → choose one reading, mark it `\hyp{}`, give the other reading's result in a `\capn`.
- **manquant** (missing pages, « données insuffisantes ») → say so. A proposed completion is always labelled `\hyp{}`.
- Code → hand-trace on a small input in a table; say "tracé, non exécuté" unless it was run.

Done when the ledger holds a verdict for every question number of every source and each numbering gap is explained. Layouts: `references/corrige-mode.md`.

## 3. Write

Follow base steps 2–4 (storyboard, budget, typeset). Add `\usepackage{vispro}` after `\usepackage{visualiseit}`. QCM and fiche content comes from the audited answer, never from an official answer marked faux.

## 4. Build until green

`python scripts/build.py day/fiche.tex` — copies missing `.sty`, strips trailing `\\` from `\tab`, compiles, reports errors / overfull boxes / missing glyphs / density, and writes `fiche-contact.png`. On red, fix with `references/latex-pitfalls.md` and rerun.

Then open the contact sheet and look at every page: clipping, overlapping labels, arrows into text, empty half-pages. Zoom on doubtful pages with `pdftoppm -f N -l N -r 110 -png fiche.pdf z`.

Done when the build prints GREEN and every page of the contact sheet has been inspected.

## 5. QCM

When quizzes are wanted, use the `qcm-study-quiz` skill: one QCM per day, built from the audited answers, with ambiguous items phrased around the `\hyp` reading.

## 6. Bundle

Copy `assets/pack.example.json` next to the pack, fill it, run `python scripts/bundle.py pack.json`. The output works alone: CSS `:target` navigation without JavaScript, pages as JPEG images (no PDF viewer needed), QCMs in `iframe srcdoc`, PDFs downloadable up to the configured size. The script fails on any dead internal link.

Done when it prints OK. If Chrome is installed, also open it headless once (`--headless=new --dump-dom file:///…#f01`) and confirm the fiche section is present.

## 7. Report

Give the bundle path and size, the fiche PDFs and sources, the audit tally (faux / ambigu / manquant with question numbers), and what was not verified (code not executed, unreadable scan zones).
