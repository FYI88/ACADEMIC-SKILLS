# LaTeX pitfalls seen in visualiseit fiches

Each entry: symptom → cause → fix.

## Tables

- **`! Missing number, treated as zero.` on a table row starting with `[`** → after `\midrule` (or `\\`), `[SI]` is read as an optional argument. Fix: wrap it, `{[SI]} lu & …`.
- **Density check misparses a page / a `\tab` swallows the next visual** → the `\tab` body ends with `\\` right before `}`; `\tab` already adds `\\`. `build.py` strips it automatically.
- **Overfull `\hbox` in a table row** → a `\rep{}`/`\hi{}` chip or an unbreakable code string is wider than its `p{}` column. Widen that column and narrow the prose column. Sum of `p{}` widths: 3 columns ≤ 15.2 cm, 4 columns ≤ 14.4 cm; each extra column costs about 0.4 cm of padding.
- **Code in a table cell breaks** → use `\texttt{}` with `\_` and `\$`; never `lstlisting` or `\verb` inside `\tab`.

## Titles and text

- **Overfull `\hbox` on a `\pg` line** → the 28 pt title is longer than one line. Shorten the title (about 32 characters max).
- **`$` errors inside highlights** → `\hi{...$x$...}` placed inside math mode. Use `\hi{}` in text mode with inline math inside, or `\boxed{}` in math.
- **Listings show `Ã©` or fail on `é`** → accented letters in `lstlisting` need the `literate` table in `vispro.sty`; add any missing symbol there.
- **`lstlisting` inside a macro argument (`\beside`, `\versus`, `\fig`) fails** → verbatim cannot be a macro argument. Use the `origside`/`corrside`/`leftside`/`rightside` environments.

## TikZ

- **`TeX capacity exceeded (input stack size)`** → deeply nested `\foreach` with macro-built labels. Flatten the loop, or precompute with `\pgfmathtruncatemacro` outside the inner loop.
- **`\band` fails or draws nonsense** → very large endpoints (e.g. 65536) or math in labels. Rescale the axis (Ko instead of o, powers of two as exponents) and keep labels plain text.
- **Arrows or labels outside the page** → TikZ figures are centred but not clipped. Keep x within about −1…16 cm; long labels get `text width` or a line break.
- **`\node[foo,draw,...]` with an undefined style name** → silent wrong look or an error. Use only styles defined in `visualiseit.sty` (`boxstep`, `given`, `marked`, `dstart`, `ddec`, `dend`, `flow`).

## Sources and rendering

- **pdftoppm hangs or times out on a phone-scan PDF** → pages are huge embedded images. Extract with `pdfimages -j` (JPEG) or render with `-scale-to 1400`; `sources.py` does both.
- **Tools fail on paths with accents or `–`** → copy the PDF to an ASCII name first (`sources.py` does it).
- **`read` says an image file does not exist right after creating it** → retry once; the file system can lag the shell.
