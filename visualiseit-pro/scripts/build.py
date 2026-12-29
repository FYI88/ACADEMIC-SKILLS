#!/usr/bin/env python3
"""One-command checked build for visualiseit fiches. Prints GREEN or RED per file.

Usage: python build.py fiche.tex [more.tex ...] [--overfull 1.5] [--no-contact] [--dpi 55] [--cols 3]

For each .tex:
  1. copies visualiseit.sty / vispro.sty next to it when used and missing,
  2. strips a trailing \\\\ from every \\tab body (\\tab adds its own),
  3. runs pdflatex (nonstop, halt on error),
  4. scans the log: first error + line, overfull boxes above --overfull pt, missing glyphs,
  5. runs the base density check (code listings count as visuals),
  6. writes <name>-contact.png: every page on one sheet, numbered, to inspect by eye.
Exit 1 if any file is RED. Needs pdflatex, pdftoppm and Pillow.
"""
import argparse
import contextlib
import importlib.util
import io
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRO = HERE.parent
BASE = PRO.parent / "visualiseit"


# ---------------------------------------------------------------- styles
def ensure_styles(tex: Path, src: str):
    for pkg, origin in (("visualiseit", BASE / "assets" / "visualiseit.sty"),
                        ("vispro", PRO / "assets" / "vispro.sty")):
        if re.search(r"\\usepackage(\[[^\]]*\])?\{" + pkg + r"\}", src):
            dst = tex.parent / f"{pkg}.sty"
            if not dst.exists():
                if not origin.exists():
                    sys.exit(f"missing {origin}")
                shutil.copyfile(origin, dst)
                print(f"  copied {pkg}.sty")


# ---------------------------------------------------------------- \tab fix
def _closes(s, k):
    b, j = 0, k - 1
    while j >= 0 and s[j] == "\\":
        b, j = b + 1, j - 1
    return b % 2 == 0


def _match(s, k):
    depth = 0
    while k < len(s):
        if s[k] == "{" and _closes(s, k):
            depth += 1
        elif s[k] == "}" and _closes(s, k):
            depth -= 1
            if depth == 0:
                return k
        k += 1
    raise ValueError("unbalanced braces after \\tab")


def fix_tabs(s: str) -> str:
    out, i = [], 0
    while (j := s.find("\\tab{", i)) != -1:
        out.append(s[i:j])
        a0 = _match(s, j + 4)
        k = a0 + 1
        while s[k].isspace():
            k += 1
        if s[k] != "{":
            out.append(s[j:k]); i = k; continue
        a1 = _match(s, k)
        body = s[k + 1:a1].rstrip()
        while body.endswith("\\\\"):
            body = body[:-2].rstrip()
        out.append("\\tab" + s[j + 4:a0 + 1] + "{" + body + "}")
        i = a1 + 1
    out.append(s[i:])
    return "".join(out)


# ---------------------------------------------------------------- compile + log
def compile_tex(tex: Path):
    r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex.name],
                       cwd=tex.parent, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=600)
    log = tex.with_suffix(".log").read_text(encoding="utf-8", errors="replace") \
        if tex.with_suffix(".log").exists() else r.stdout
    return r.returncode, log


def scan_log(log: str, limit: float):
    problems = []
    m = re.search(r"^! (.+)$", log, re.M)
    if m:
        ln = re.search(r"^l\.(\d+)(.*)$", log[m.end():], re.M)
        problems.append(f"ERROR {m.group(1)}" + (f" at line {ln.group(1)}:{ln.group(2)[:60]}" if ln else ""))
    for m in re.finditer(r"Overfull \\([hv])box \(([\d.]+)pt too \w+\)(.*)", log):
        if float(m.group(2)) > limit:
            problems.append(f"overfull {m.group(1)}box {float(m.group(2)):.1f}pt{m.group(3).rstrip()}")
    for m in re.finditer(r"Missing character: There is no (.+?) in font", log):
        problems.append(f"missing glyph {m.group(1)}")
    pages = re.search(r"Output written on .*?\((\d+) pages?", log)
    return problems, int(pages.group(1)) if pages else 0


# ---------------------------------------------------------------- density
def density(tex: Path):
    spec = importlib.util.spec_from_file_location("check_density", BASE / "scripts" / "check_density.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.VISUAL_ENVS = tuple(mod.VISUAL_ENVS) + ("lstlisting", "verbatim")
    buf, argv = io.StringIO(), sys.argv
    sys.argv = ["check_density.py", str(tex)]
    try:
        with contextlib.redirect_stdout(buf):
            code = mod.main()
    finally:
        sys.argv = argv
    fails = [l for l in buf.getvalue().splitlines() if l.startswith("FAIL")]
    return code == 0, fails


# ---------------------------------------------------------------- contact sheet
def contact(pdf: Path, out: Path, dpi: int, cols: int):
    from PIL import Image, ImageDraw
    tmp = Path(tempfile.mkdtemp(prefix="contact_"))
    try:
        subprocess.run(["pdftoppm", "-r", str(dpi), "-png", str(pdf), str(tmp / "p")], check=True)
        files = sorted(tmp.glob("p-*.png"), key=lambda p: int(p.stem.split("-")[-1]))
        ims = [Image.open(p).convert("RGB") for p in files]
        w, h = ims[0].size
        rows, pad = (len(ims) + cols - 1) // cols, 24
        sheet = Image.new("RGB", (cols * w + (cols + 1) * pad, rows * (h + pad) + pad), (90, 90, 90))
        d = ImageDraw.Draw(sheet)
        for i, im in enumerate(ims):
            r, c = divmod(i, cols)
            x, y = pad + c * (w + pad), pad + r * (h + pad)
            sheet.paste(im, (x, y))
            d.rectangle([x, y, x + 34, y + 18], fill=(0, 0, 0))
            d.text((x + 5, y + 3), f"p{i + 1}", fill=(255, 255, 255))
        sheet.save(out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("tex", nargs="+")
    ap.add_argument("--overfull", type=float, default=1.5, help="ignore overfull boxes up to this many pt")
    ap.add_argument("--no-contact", action="store_true")
    ap.add_argument("--dpi", type=int, default=55)
    ap.add_argument("--cols", type=int, default=3)
    a = ap.parse_args()

    red = 0
    for t in a.tex:
        tex = Path(t).resolve()
        print(f"== {tex.name}")
        src = tex.read_text(encoding="utf-8")
        ensure_styles(tex, src)
        fixed = fix_tabs(src)
        if fixed != src:
            tex.write_text(fixed, encoding="utf-8")
            print("  stripped trailing \\\\ in \\tab")

        code, log = compile_tex(tex)
        problems, n = scan_log(log, a.overfull)
        if code and not any(p.startswith("ERROR") for p in problems):
            problems.insert(0, f"ERROR pdflatex exit {code} (see {tex.with_suffix('.log').name})")
        ok_density, fails = density(tex)
        problems += [f"density {f}" for f in fails]

        if n and not a.no_contact:
            sheet = tex.with_name(tex.stem + "-contact.png")
            contact(tex.with_suffix(".pdf"), sheet, a.dpi, a.cols)
            print(f"  contact sheet: {sheet}")
        for p in problems:
            print("  - " + p)
        state = "RED" if problems else "GREEN"
        red += bool(problems)
        print(f"  {state}: {n} pages")
    return 1 if red else 0


if __name__ == "__main__":
    sys.exit(main())
