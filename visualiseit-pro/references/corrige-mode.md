# Corrigé mode — page layouts for audited corrections

Preamble: `\usepackage{visualiseit}` then `\usepackage{vispro}`.

## Verdict ledger (first page of a corrigé, or first page per source)

One row per question number of the source, including the ones that are fine. The ledger is the visual that tells the student where the official correction can be trusted.

```latex
\pg{CC 2 · BILAN}{Que vaut la correction officielle ?}
\tab{>{\centering\arraybackslash}p{1.1cm} >{\centering\arraybackslash}p{2.0cm} >{\centering\arraybackslash}p{4.0cm} >{\raggedright\arraybackslash}p{7.3cm}}{%
\textbf{Q} & \textbf{Verdict} & \textbf{Réponse} & \textbf{Pourquoi}\\
\midrule
1 & \vok & \rep{a, b, c} & trois écritures de $2^{16}$ o\\
7 & \vflou & \rep{b} & « 2-associative, 4 voies » : \hyp{4 voies}\\
10–15 & \vmanque & --- & pages 4 et 5 absentes du fichier\\
22 & \vfaux & \rep{AND AX,0EFDFh} & aucune option proposée n'efface les bits 5 et 12}
\pctbars{Juste/70,Faux/10,Ambigu/5,Manquant/15}
```

Size the answer column for the widest `\rep{}`: the chip has padding and does not wrap, so a narrow column overflows.

## Official vs corrected (wrong program or wrong derivation)

```latex
\begin{origside}
\begin{lstlisting}
      CMP AL,[SI]
      JLE Etq1      ; garde le plus petit
\end{lstlisting}
\end{origside}
\begin{corrside}
\begin{lstlisting}
      CMP AL,[SI]
      JAE garde     ; garde le plus grand
\end{lstlisting}
\end{corrside}
```

Always pair it with the **proof** visual — a trace table on a small input where the two versions diverge:

```latex
\tab{lccc}{{[SI]} lu & 7 & 12 & 3\\
\midrule
AL (support) & 5 & 5 & \hit{3}\\
AL (corrigé) & 7 & 12 & \hic{12}}
```

(The `{[SI]}` braces matter: see latex-pitfalls.md.)

## Error table (several small faults in one program)

`Ligne | Problème | Conséquence` with `\hit{}` on the consequence. Keep it before the corrected listing, so the eye goes fault → fix.

## Ambiguous statement

Answer under the chosen reading, flag it, and give the alternative in one caption:

```latex
\hyp{150 lu en décimal (96h), comme Emu8086}
\capn{Si 150h : adresse 72650h.}
```

## Missing data

Write the verdict, never a guessed answer. If a completion helps learning (e.g. a plausible chip layout), draw it under `\hyp{}` and keep the official « données insuffisantes » visible on the same page.

## Code that was not executed

`\capn{Tracé à la main, non exécuté dans l'émulateur.}` under the trace table. Remove it only after an actual run.
