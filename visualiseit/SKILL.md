---
name: visualiseit
description: Turn course notes, engineering problems, TDs and professor corrections into concise illustrated revision sheets, worked solutions and exam practice. Use for Guidong-style LaTeX PDFs, visual ELI10 explanations, or teaching how and why to choose formulas with minimal reading.
---

# visualiseit

Default to French for study materials. Follow explicit language, format and scope requests. For a quick chat question use one simple visual or example inline. For study documents deliver the compiled PDF and editable LaTeX by default.

## Read the problem

- Map every requested exercise and subquestion to its source. Inspect rendered pages wherever extraction garbles indices, signs, units or diagrams. Match the professor's notation and numbering.
- Identify what is given, what is sought and what the student must recognize even when formulas are provided. Separate facts from assumptions. Ask only for essential missing inputs that prevent a useful answer.
- For a fiche, group by the question each method answers. For a TD, keep problem order and solve each part. For a CC blanc, match the provided exams' difficulty, duration and permitted aids, label new questions as practice and keep the worked correction separate unless requested together.

## Teach through the picture

1. Title the section with a short concrete question. Show a three-step path from clue to applicable condition to formula or action. Explain why the condition matters.
2. Draw the mechanism before calculating. Use an annotated cross-section for geometry, a timeline for phase, a threshold axis for bands, or a decision tree for competing formulas. Label variables at their point of use. Show what changes when one input changes.
3. Use beginner-friendly sentences with precise engineering notation. Define unfamiliar symbols once. Show symbolic relation, necessary rearrangement, unit conversion, substitution and result. Keep the reasoning step a beginner might miss. Skip repetitive arithmetic using a small table.
4. End with a check or a trap and a short recall question when useful. Prefer a test the student can perform, such as recovering the input by reversing the formula. Avoid long introductions, repeated summaries and fixed headings that add no information.

## Typeset

Copy assets/visualiseit.tex into the task workspace. Replace the example, running headers and footer. Preserve A4, 11 pt Latin Modern, 28 pt serif titles, thin rules, booktabs, white paper and black linework. Use pale gray for checks and #FFF1A0 sparingly for decisions or final results. Keep printouts readable in grayscale.

Use \head for the question, \go for three short boxes, \sub for steps, \hi for brief results and \panel for checks. Use \band only for schematic intervals. Compute plotted positions from data for scaled graphs. Draw original vector diagrams with TikZ, adding PGFPlots for quantitative plots when available. Keep captions adjacent. Split crowded sections before shrinking type.

## Verify

Recalculate values independently with unrounded intermediates. Check dimensions, boundary cases, signs and any alternative interpretation that changes the answer. Explain discrepancies with a supplied correction briefly and show the assumption behind each result. Check all requested parts and score totals.

Compile with pdfLaTeX using halt-on-error. Inspect the log for overflow and missing symbols. Render every page with pdftoppm or equivalent, check labels, arrows, clipping, whitespace and page breaks, then fix and rerender. Ensure the delivered source compiles without private paths and include any dependencies. Report any unresolved limitation accurately.
