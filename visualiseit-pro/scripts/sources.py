#!/usr/bin/env python3
"""Inventory and extract course PDFs, whether text or phone scans.

Usage: python sources.py PATH [PATH ...] --out DIR [--max-side 1400] [--render-all]

PATH is a PDF or a folder (searched recursively for *.pdf). For each PDF:
  - copies it to DIR/src/<ascii-name>.pdf (poppler tools choke on some accents),
  - extracts text to DIR/text/<name>.txt (pages separated by form feeds),
  - classifies every page: text (has real text), scan (image, no text), other,
  - writes a JPEG per scan page to DIR/pages/<name>-pNN.jpg, longest side <= --max-side
    (embedded JPEGs are pulled out directly with pdfimages, which is fast on huge scans),
  - writes DIR/inventory.md with one row per file and one line per scan page.
Needs poppler (pdfinfo, pdftotext, pdfimages, pdftoppm) and Pillow.
"""
import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

from PIL import Image

TEXT_MIN_CHARS = 80  # non-space characters for a page to count as text


def run(cmd, timeout=600):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout)


def ascii_name(name: str) -> str:
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()
    return s or "source"


def n_pages(pdf: Path) -> int:
    m = re.search(r"^Pages:\s+(\d+)", run(["pdfinfo", str(pdf)]).stdout, re.M)
    return int(m.group(1)) if m else 0


def images_by_page(pdf: Path) -> dict:
    pages = {}
    for line in run(["pdfimages", "-list", str(pdf)]).stdout.splitlines()[2:]:
        f = line.split()
        if len(f) >= 9 and f[2] == "image":
            pages.setdefault(int(f[0]), []).append({"w": int(f[3]), "h": int(f[4]), "enc": f[8]})
    return pages


def shrink_to_jpeg(src: Path, dst: Path, max_side: int):
    im = Image.open(src).convert("RGB")
    im.thumbnail((max_side, max_side))
    im.save(dst, "JPEG", quality=82, optimize=True)


def extract_page(pdf: Path, page: int, imgs: list, dst: Path, max_side: int):
    tmp = Path(tempfile.mkdtemp(prefix="src_"))
    try:
        if len(imgs) == 1 and imgs[0]["enc"] == "jpeg":
            run(["pdfimages", "-j", "-f", str(page), "-l", str(page), str(pdf), str(tmp / "i")])
        else:
            run(["pdftoppm", "-f", str(page), "-l", str(page), "-scale-to", str(max_side),
                 "-jpeg", str(pdf), str(tmp / "i")])
        got = sorted(tmp.iterdir(), key=lambda p: p.stat().st_size, reverse=True)
        if not got:
            return False
        shrink_to_jpeg(got[0], dst, max_side)
        return True
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-side", type=int, default=1400)
    ap.add_argument("--render-all", action="store_true", help="also render text pages")
    a = ap.parse_args()

    out = Path(a.out)
    for d in ("src", "text", "pages"):
        (out / d).mkdir(parents=True, exist_ok=True)

    pdfs = []
    for p in map(Path, a.paths):
        pdfs += sorted(p.rglob("*.pdf")) if p.is_dir() else [p]

    rows, details, used = [], [], set()
    for pdf in pdfs:
        name = ascii_name(pdf.stem)
        while name in used:
            name += "-b"
        used.add(name)
        local = out / "src" / f"{name}.pdf"
        shutil.copyfile(pdf, local)

        total = n_pages(local)
        txt = out / "text" / f"{name}.txt"
        run(["pdftotext", "-layout", str(local), str(txt)])
        texts = txt.read_text(encoding="utf-8", errors="replace").split("\f") if txt.exists() else []
        imgs = images_by_page(local)

        kinds = {}
        for pg in range(1, total + 1):
            chars = len(re.sub(r"\s", "", texts[pg - 1])) if pg - 1 < len(texts) else 0
            kinds[pg] = "text" if chars >= TEXT_MIN_CHARS else ("scan" if pg in imgs else "other")

        rendered = []
        for pg, kind in kinds.items():
            if kind == "scan" or a.render_all:
                dst = out / "pages" / f"{name}-p{pg:02d}.jpg"
                try:
                    ok = extract_page(local, pg, imgs.get(pg, []), dst, a.max_side)
                except subprocess.TimeoutExpired:
                    ok = False
                rendered.append((pg, kind, dst if ok else None))
                print(f"  {name} p{pg}: {kind} -> {dst.name if ok else 'FAILED'}", flush=True)

        n_text = sum(k == "text" for k in kinds.values())
        n_scan = sum(k == "scan" for k in kinds.values())
        mb = pdf.stat().st_size / 1e6
        rows.append(f"| {pdf.name} | `{name}` | {total} | {n_text} | {n_scan} | {mb:.1f} |")
        if rendered:
            details.append(f"\n### {pdf.name}\n")
            details += [f"- p{pg} ({kind}): " + (f"`pages/{d.name}`" if d else "**extraction failed**")
                        for pg, kind, d in rendered]
        print(f"{pdf.name}: {total} p, {n_text} text, {n_scan} scan, {mb:.1f} MB", flush=True)

    inv = ["# Source inventory", "",
           "| File | Key | Pages | Text p. | Scan p. | MB |", "|---|---|---|---|---|---|", *rows,
           "", "Text: `text/<key>.txt`. Gaps in printed page or question numbers: check by eye and note here.",
           "", "## Page images", *details, ""]
    (out / "inventory.md").write_text("\n".join(inv), encoding="utf-8")
    print("OK", out / "inventory.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
