#!/usr/bin/env python3
"""Flag text-heavy pages in a visualiseit .tex file.

Usage: python check_density.py sheet.tex [--max-words 110] [--max-run 45] [--min-visuals 2]

A page starts at \\pg, \\head, \\newpage or \\clearpage. For each page the
script counts visuals and prose words (math, figures, tables and commands
removed) and prints FAIL when the page breaks the text budget:
  - fewer than --min-visuals visuals
  - \\go used more than once, or \\go as the only visual
  - more than --max-words prose words on the page
  - a prose run longer than --max-run words between two visuals
Exit code 1 when any page fails. It is a heuristic: always look at the
rendered pages too.
"""
import argparse
import re
import sys

MARK = "\x00"
# macros that ARE a visual (removed with all their {..} arguments, counted)
VISUAL_MACROS = ("fig", "tab", "pctbars", "unitchain", "timeline", "venn", "layers",
                 "iconarray", "band", "beforeafter", "go", "trap", "recall", "tikz")
# structural macros removed with their arguments, not counted
STRUCT_MACROS = ("pg", "head", "sub", "sous", "vishead", "capn")
VISUAL_ENVS = ("tikzpicture", "tabular", "tabular*", "tabularx", "lstlisting", "verbatim")  # code is shown, not prose
MATH_ENVS = ("equation", "equation*", "align", "align*")
PAGE_RE = re.compile(r"\\pg\{|\\head\{|\\newpage|\\clearpage")


def skip_args(text: str, j: int) -> int:
    """Return index after any [..] and {..} arguments starting at j."""
    while True:
        k = j
        while k < len(text) and text[k] in " \t\r\n":
            k += 1
        if k < len(text) and text[k] == "[":
            end = text.find("]", k)
            j = end + 1 if end != -1 else len(text)
            continue
        if k >= len(text) or text[k] != "{":
            return j
        depth = 0
        while k < len(text):
            c = text[k]
            if c == "{" and text[k - 1] != "\\":
                depth += 1
            elif c == "}" and text[k - 1] != "\\":
                depth -= 1
                if depth == 0:
                    break
            k += 1
        j = k + 1


def replace_macros(text: str, names, repl: str) -> tuple[str, list[str]]:
    pat = re.compile(r"\\(" + "|".join(names) + r")(?![a-zA-Z])")
    out, found, i = [], [], 0
    while (m := pat.search(text, i)):
        out.append(text[i:m.start()])
        found.append(m.group(1))
        out.append(repl)
        i = skip_args(text, m.end())
    out.append(text[i:])
    return "".join(out), found


def analyse(page: str):
    page = re.sub(r"(?<!\\)%.*", "", page)
    n_env = 0
    for env in VISUAL_ENVS:
        e = re.escape(env)
        page, k = re.subn(rf"\\begin\{{{e}\}}.*?\\end\{{{e}\}}", MARK, page, flags=re.S)
        n_env += k
    for env in MATH_ENVS:
        e = re.escape(env)
        page = re.sub(rf"\\begin\{{{e}\}}.*?\\end\{{{e}\}}", " ", page, flags=re.S)
    page, found = replace_macros(page, VISUAL_MACROS, MARK)
    page, _ = replace_macros(page, STRUCT_MACROS, " ")
    page = re.sub(r"\\\[.*?\\\]", " ", page, flags=re.S)
    page = re.sub(r"\$[^$]*\$", " x ", page)
    page = re.sub(r"\\[a-zA-Z@]+\*?", " ", page)
    runs = [len(re.findall(r"[^\W\d_]{2,}", r)) for r in page.split(MARK)]
    return n_env + len(found), found.count("go"), runs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("tex")
    ap.add_argument("--max-words", type=int, default=110)
    ap.add_argument("--max-run", type=int, default=45)
    ap.add_argument("--min-visuals", type=int, default=2)
    a = ap.parse_args()

    src = open(a.tex, encoding="utf-8").read()
    body = src.split(r"\begin{document}", 1)[-1]
    body = "\n".join(l for l in body.splitlines() if not l.lstrip().startswith(r"\newcommand"))
    starts = [m.start() for m in PAGE_RE.finditer(body)] or [0]
    chunks = [body[s:e] for s, e in zip(starts, starts[1:] + [len(body)])]
    # merge chunks that contain only a page break into the next one
    pages, carry = [], ""
    for c in chunks:
        if re.fullmatch(r"\s*\\(newpage|clearpage)\s*", c):
            carry += c
            continue
        pages.append(carry + c)
        carry = ""
    pages = [p for p in pages if p.replace(r"\end{document}", "").strip()]

    failed = 0
    for i, page in enumerate(pages, 1):
        t = re.search(r"\\(?:pg|head)\{[^}]*\}\{([^}]*)\}", page)
        name = t.group(1) if t else "(untitled)"
        n_vis, n_go, runs = analyse(page)
        total, longest = sum(runs), max(runs or [0])
        problems = []
        if n_vis < a.min_visuals:
            problems.append(f"{n_vis} visual(s) < {a.min_visuals}")
        if n_go > 1:
            problems.append(f"\\go used {n_go}x")
        if n_go and n_vis == n_go:
            problems.append("\\go is the only visual")
        if total > a.max_words:
            problems.append(f"{total} prose words > {a.max_words}")
        if longest > a.max_run:
            problems.append(f"prose run of {longest} words: draw it instead")
        failed += bool(problems)
        print(f"{'FAIL' if problems else 'ok  '} p{i:02d} visuals={n_vis:2d} words={total:3d}  {name}"
              + ("  -> " + "; ".join(problems) if problems else ""))
    print(f"\n{len(pages) - failed}/{len(pages)} pages within budget")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
