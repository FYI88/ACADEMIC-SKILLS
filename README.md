<div align="center">

# Academic Skills
## Study & Revision Skills for AI Agents

**Picture-first revision sheets, worked solutions and exam practice, packaged as agent skills.**

![Skills](https://img.shields.io/badge/Skills-3-61DAFB?style=for-the-badge)
![Agents](https://img.shields.io/badge/Agents-Claude%20%7C%20Codex%20%7C%20OpenCode%20%7C%20Pi%20%7C%20Hermes-107c41?style=for-the-badge)
![LaTeX](https://img.shields.io/badge/LaTeX-pdfLaTeX%20%2B%20TikZ%20%2B%20PGFPlots-008080?style=for-the-badge&logo=latex&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-3178C6?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Active-2ea44f?style=for-the-badge)

Created & Maintained by **FYI88**

</div>

---

## Skills

| Skill | What it does |
|---|---|
| [visualiseit](visualiseit/SKILL.md) | Turns course notes, TDs and corrections into picture-first LaTeX PDFs (graphs, diagrams, decision trees, annotated formulas) with almost no text. French by default, any subject. |
| [visualiseit-pro](visualiseit-pro/SKILL.md) | Builds a whole exam pack on top of visualiseit: inventories PDFs and phone scans, audits the professor's corrections question by question (juste / faux / ambigu / manquant), compiles every fiche through one GREEN/RED build, and ships fiches + quizzes + original documents as one phone-friendly HTML file. |
| [qcm-study-quiz](qcm-study-quiz/SKILL.md) | Creates self-contained HTML study quizzes (QCM) from course material in the "Billet de Tanger" template v2: hints, explanations, balanced answer positions, one double-clickable file. |

## visualiseit at a glance

<p align="center">
<img src="docs/gallery-1.png" width="24%"> <img src="docs/gallery-2.png" width="24%"> <img src="docs/gallery-3.png" width="24%"> <img src="docs/gallery-4.png" width="24%">
</p>

- **30+ visual recipes**: [catalogue](visualiseit/references/visual-catalog.md) · [gallery PDF](visualiseit/assets/gallery.pdf)
- **Text budget the agent must respect**: at least 2 visuals per page, at most 2 short sentences between them
- **Density checker**: `python visualiseit/scripts/check_density.py sheet.tex` flags pages with too much text
- **Reference examples**: full 16-page and 6-page sheets in `visualiseit/references/examples/`

## visualiseit-pro at a glance

- **Source inventory**: `scripts/sources.py` sorts text pages from scans and extracts scan pages as images in seconds, even from 50 MB phone-photo PDFs
- **Correction audit**: every official answer gets a verdict; wrong ones are shown next to a corrected, traced version; ambiguities get an explicit `\hyp{}` assumption
- **One-command build**: `python visualiseit-pro/scripts/build.py fiche.tex` fixes table glitches, compiles, flags errors, overflows, missing glyphs and text-heavy pages, and writes a contact sheet of every page
- **Single-file bundle**: `scripts/bundle.py pack.json` packs fiches, quizzes and source documents into one HTML file that navigates without JavaScript and reads on a phone
- Requires `visualiseit` installed next to it, plus Poppler (`pdftoppm`, `pdfimages`) and Pillow

## Install

```bash
git clone https://github.com/FYI88/ACADEMIC-SKILLS.git
cp -r ACADEMIC-SKILLS/visualiseit ACADEMIC-SKILLS/visualiseit-pro ACADEMIC-SKILLS/qcm-study-quiz ~/.agents/skills/
```

```powershell
git clone https://github.com/FYI88/ACADEMIC-SKILLS.git
Copy-Item -Recurse ACADEMIC-SKILLS\visualiseit, ACADEMIC-SKILLS\visualiseit-pro, ACADEMIC-SKILLS\qcm-study-quiz "$env:USERPROFILE\.agents\skills\"
```

Works with any agent that loads `SKILL.md` folders (Claude Code, Codex, OpenCode, Pi, Hermes). Requires a TeX distribution with TikZ and PGFPlots (TeX Live or MiKTeX).
