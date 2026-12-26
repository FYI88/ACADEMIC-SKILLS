# Visual catalogue

Pick the visual from the question the student must answer, not from the topic.
Every macro below is defined in `assets/visualiseit.sty`; every recipe is drawn in
`assets/gallery.tex` (compile it to see them). The quality bar is
`references/examples/` — copy their drawing habits, not just the macros.

Palette (fills only, lines stay black): `yellowmark` result · `givenblue` given/zone ·
`traprose` trap · `checkgreen` check. Text versions: `\hi` `\hig` `\hit` `\hic`.

## 1. Lookup: question → visual

| The student asks… | Visual | Macro / recipe |
|---|---|---|
| What does each symbol mean? | Annotated formula | `\ann{x}{position (m)}`, `\annup` |
| How does Y change with X? | Function plot, key point marked | PGFPlots `vis`, `main`, `keypt` |
| What if X doubles / increases? | Before → after | `\beforeafter{}{}{}` |
| Which formula do I use? | Decision tree | `dstart`, `ddec`, `dend` nodes |
| Which case / range am I in? | Interval drawn to scale | `\band{lo}{hi}{label}{axis}{min}{max}` |
| Which items pass a threshold? | Axis with points + coloured zone | recipe 3.2 |
| Which integer cases satisfy it? | Point lattice + region | recipe 3.3 |
| How do I convert units? | Unit chain | `\unitchain{km/{\times10^3}, m/}` |
| How much is left / lost? | Proportion bars | `\pctbars{label/pct, …}` |
| How many out of N? | Icon array / pictograms | `\iconarray{N}{cols}{k}`, `\student` |
| Which method is which? | Picture + one-line caption grid | recipe 4.3 (`examples/sampling/methodes.tex`) |
| Do the effects cancel? | Signed arrow sum | recipe 4.4 |
| Two readings of the statement? | Range bars side by side | recipe 4.5 |
| Combine two effects in quadrature? | Right triangle | recipe 4.6 |
| What is physically happening? | Cross-section / rays / field arrows | recipes 2.x |
| Angle, phase, cycle? | Phase wheel + wave | recipe 2.4 |
| Overlap, spreading, tolerance? | Pulses on a time axis | recipe 2.5 |
| Order of events / history? | Timeline | `\timeline{year/label, …}` |
| What does this SQL return? | Venn + mini tables | `\venn{A}{B}{inter|left|right|union|leftonly}` |
| Which layer / level? | Layer stack | `\layers{top,…,bottom}{index}` |
| What does the loop do? | Step-trace table, changed cells in yellow | recipe 5.4 |
| What is the common mistake? | Wrong vs right | `\trap{wrong}{right}` |
| Can I recall it? | Recall card, answer upside down | `\recall{q}{a}` |
| Where does it all fit? | One-page concept map | recipe 5.5 |
| Compare values inside a table | Inline mini-visuals | `\mbar \mspark \mdelta \mrange \mring \mno \mdots` |

## 2. Mechanism drawings (draw before calculating)

**2.1 Cross-section with callouts** — concentric/stacked parts, leader lines to labels on the right.
```latex
\fig{\foreach \r/\c in {1.9/black!18,1.55/white,.78/yellowmark}\draw[fill=\c](0,0)circle(\r);
\draw[->](0,0)--(.78,0)node[midway,above]{$a$};
\foreach \y/\t/\u in {1.75/1.6/{Revêtement},1.1/.6/{Gaine $n_2$},.55/-.4/{Cœur}}{\draw(.22,\y)--(2.3,\t)node[right]{\u};}}
```
**2.2 Rays and angles** — always draw the normal dashed, mark angles with arcs, shade the denser medium `softgray`.
```latex
\fig{\fill[softgray](-4,0)rectangle(4,-2.6);\draw(-4,0)--(4,0);
\draw[dashed](0,-2.6)--(0,2.8)node[above]{normale};
\draw[flow](-3,2.4)--(0,0);\draw[flow](0,0)--(1.5,-2.3);
\draw(0,1.2)arc(90:141:1.2);\node at(-.55,1.5){$i$};
\draw(0,-1.2)arc(-90:-57:1.2);\node at(.45,-1.55){$r$};}
```
**2.3 Field / vector grids** — compute arrow length from the formula in a `\foreach` with `\pgfmathsetmacro`; dashed lines at zeros (see `examples/example-waveguides.tex` p.1).

**2.4 Phase wheel + wave** — arc filled `yellowmark` for the fraction of a turn, cosine beside it with dashed markers.
```latex
\fig{\draw[gray!45,line width=6pt](0,0)circle(1.4);
\draw[line width=6pt,yellowmark](1.4,0)arc(0:288:1.4);\draw[->,thick](1.4,0)arc(0:288:1.4);
\node at(0,0){\Large $288^\circ$};
\draw[->](2.6,0)--(13,0)node[right]{$z$};
\draw[thick]plot[domain=0:1,samples=80](3+9*\x,{cos(360*\x)});}
```
**2.5 Pulses / overlap** — Gaussians `exp(-k*u*u)` centred on bit slots, `<->` for the period.
```latex
\fig{\draw[->](0,0)--(7,0)node[right]{$t$};
\foreach \z in {1.5,3.5,5.5}{\draw[domain=-1.4:1.4,samples=60,variable=\u]plot({\z+\u},{1.1*exp(-2*\u*\u)});}
\draw[<->](1.5,1.5)--(3.5,1.5)node[midway,above]{$T_B$};}
```
**2.6 Cone / sector** — `\draw[fill=yellowmark](0,0)--(\a:4.5)--(-\a:4.5)--cycle;` with the half-angle at the tip; two cones side by side to compare media.

**2.7 Spectrum with FWHM** — Gaussian peak, dashed line at half-max, `<->` for the width (`example-optical-fibres.tex` p.9).

## 3. Graphs and axes

**3.1 Function plot** (PGFPlots, `vis` / `vis small` / `vis wide`)
```latex
\begin{tikzpicture}\begin{axis}[vis small,xlabel=$t$ (s),ylabel=$x$ (m),xmin=0,xmax=4.4,ymin=0,ymax=20]
\addplot[fill=givenblue,draw=none,domain=2:4] {x^2} \closedcycle;  % shaded zone
\addplot[main,domain=0:4] {x^2};   \addplot[alt,domain=0:4] {2*x};
\addplot[keypt] coordinates {(2,4)(4,16)};
\node[right=2pt] at (axis cs:2,4){$(2;4)$};
\end{axis}\end{tikzpicture}
```
Compute every plotted point from the data. Label the key point with its coordinates.

**3.2 Axis with points and a pass zone** — `\draw[yellowmark,line width=6pt](0,0)--(18,0);` for the zone, `\fill(x,0)circle(2pt)node[below]{name\\value}` for items. Scale `x=` so the axis fits 15–16 cm.

**3.3 Point lattice + region** — grey circles for all integer pairs, filled dots for valid ones, region `yellowmark` (`example-waveguides.tex` p.3).

**3.4 Interval to scale** — `\band{8.79}{14.58}{monomode}{$f$ (GHz)}{0}{20}` (dot decimals in, comma decimals out).

## 4. Comparisons

**4.1 Proportion bars** — `\pctbars{0 dB/100,3 dB/50.1,10 dB/10}`.

**4.2 Icon array** — `\iconarray{40}{10}{12}`; for richer scenes use `\student{x}{y}{colour}{variant}` (see `examples/sampling/`).

**4.3 Picture + caption grid** — two columns of small drawings, each with a bold name and ONE caption line. This replaces a paragraph per method.
```latex
\node[anchor=north west,font=\bfseries] at (x,y) {Stratifié};
\node[anchor=north west,font=\footnotesize,text width=4.3cm] at (x,y-.34) {Tirage dans chaque filière.};
```
**4.4 Signed arrow sum** — one arrow per contribution, the total thick on a yellow strip.
```latex
\fig{\draw[->](0,0)--(14,0)node[right]{$D$};
\draw[flow](0,2.2)--(12.4,2.2)node[midway,above]{matériau $+41{,}3$};
\draw[dashed](12.4,2.2)--(12.4,1.4);\draw[flow](12.4,1.4)--(11.34,1.4)node[left]{guide $-3{,}5$};
\fill[yellowmark](0,.45)rectangle(11.34,.75);
\draw[flow,line width=1.4pt](0,.6)--(11.34,.6)node[midway,above=2pt]{total $+37{,}8$};}
```
**4.5 Range bars** — one thick bar per hypothesis on a shared axis, open circles at bounds, dashed line at the chosen value.

**4.6 Quadrature triangle** — legs = the two effects, hypotenuse = total, right-angle mark.

**4.7 Inline mini-visuals** — put the *value as a picture* in table cells:
`\mbar{65}` proportion · `\mspark{(0,1)(1,3)…}` trend · `\mdelta{-12}` signed (−30..30) ·
`\mrange{20}{55}{80}` interval · `\mring{72}` gauge · `\mno{2}` step · `\mdots{3}` exam frequency.

## 5. Logic, process, computing

**5.1 Decision tree**
```latex
\fig{\node[dstart](s) at(0,0){Énoncé};
\node[ddec](q1) at(0,-1.7){Vitesse\\constante ?};
\node[dend](f1) at(-4.5,-3.6){$x=x_0+vt$};
\node[ddec](q2) at(3.5,-3.6){Temps\\connu ?};
\draw[flow](s)--(q1); \draw[flow](q1)-|node[pos=.25,above]{oui}(f1);
\draw[flow](q1)-|node[pos=.25,above]{non}(q2);}
```
**5.2 `\go{clue}{condition}{formula}`** — three-box path. *At most once per page, never the only visual.*

**5.3 Unit chain, timeline, Venn, layers** — see macros in §1.

**5.4 Step-trace table** — columns = variables, one row per iteration, `\hi{}` on the cell that changed.

**5.5 Concept map (summary page)** — central node, 4–6 branches (`boxstep`), each leaf = a formula or a page number. One per chapter.

## 6. Layout rules for any visual

- One idea per visual. Caption ≤ 1 line, placed directly under or beside (`\beside{visual}{2–3 short lines}`).
- Labels live on the drawing at the point of use; never a legend when a label fits.
- Width ≤ 16 cm; `\fig` already centres. Split a crowded page rather than shrinking type.
- Colour only fills. Check the page in grayscale: yellow, blue, rose and green must stay distinguishable from white.
