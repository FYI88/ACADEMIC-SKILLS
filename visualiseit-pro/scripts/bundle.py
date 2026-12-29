#!/usr/bin/env python3
"""Build ONE self-contained HTML revision pack from a JSON config.

Usage: python bundle.py pack.json

- Navigation is plain links + CSS :target: clickable without JavaScript, in mail/chat previews too.
- Fiches and original documents are embedded as JPEG page images: readable on a phone, no PDF viewer.
- Fiche PDFs are always downloadable; document PDFs only up to "doc_pdf_max_mb".
- QCM HTML files are embedded in <iframe srcdoc> and keep working alone.
- Fails if any internal link has no target. Warns above 20 MB (mail limits).
Config format: see ../assets/pack.example.json. Paths are relative to the config file.
Needs pdftoppm and Pillow.
"""
import base64
import hashlib
import html
import io
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def pdf_pages_as_jpeg(pdf: Path, max_side: int, quality: int):
    tmp = Path(tempfile.mkdtemp(prefix="bundle_"))
    subprocess.run(["pdftoppm", "-scale-to", str(max_side), "-png", str(pdf), str(tmp / "p")], check=True)
    pages = []
    for png in sorted(tmp.glob("p-*.png"), key=lambda p: int(p.stem.split("-")[-1])):
        im = Image.open(png).convert("RGB")
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
        pages.append((base64.b64encode(buf.getvalue()).decode("ascii"), im.width, im.height))
        png.unlink()
    tmp.rmdir()
    return pages


def figures(pages, label):
    return "".join(
        f'<figure class="page"><img loading="lazy" alt="{esc(label)}, page {i}" width="{w}" height="{h}" '
        f'src="data:image/jpeg;base64,{b64}"><figcaption>page {i} / {len(pages)}</figcaption></figure>'
        for i, (b64, w, h) in enumerate(pages, 1))


def load(cfg_path: Path):
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    root = cfg_path.parent
    for k in ("title", "out", "days"):
        if k not in cfg:
            sys.exit(f"config: missing '{k}'")
    seen = set()
    for d in cfg["days"]:
        if not re.fullmatch(r"[A-Za-z0-9]+", str(d.get("id", ""))) or d["id"] in seen:
            sys.exit(f"config: day id must be unique alphanumeric: {d.get('id')!r}")
        seen.add(d["id"])
        paths = [d["fiche"]] + ([d["quiz"]["file"]] if d.get("quiz") else []) + [x["pdf"] for x in d.get("docs", [])]
        for p in paths:
            if not (root / p).exists():
                sys.exit(f"config: file not found: {root / p}")
        for x in d.get("docs", []):
            if not re.fullmatch(r"[A-Za-z0-9]+", str(x.get("id", ""))):
                sys.exit(f"config: doc id must be alphanumeric: {x.get('id')!r}")
    return cfg, root


def build(cfg_path: Path) -> int:
    cfg, root = load(cfg_path)
    title, kicker = cfg["title"], cfg.get("kicker", "")
    out = root / cfg["out"]
    max_side = int(cfg.get("page_max_side", 1300))
    quality = int(cfg.get("jpeg_quality", 72))
    doc_max = float(cfg.get("doc_pdf_max_mb", 1.0)) * 1e6
    store_key = "vispro_" + hashlib.sha1(title.encode()).hexdigest()[:10]
    days = cfg["days"]

    nav, sections, cards = [], [], []
    total_pages = n_quiz = 0
    for i, d in enumerate(days, 1):
        did, dtitle, sub = d["id"], d["title"], d.get("subtitle", "")
        fpdf = root / d["fiche"]
        pages = pdf_pages_as_jpeg(fpdf, max_side, quality)
        total_pages += len(pages)
        quiz = d.get("quiz")
        docs = d.get("docs", [])
        qtxt = f'QCM · {quiz["questions"]} questions' if quiz and quiz.get("questions") else "QCM"

        links = [f'<a class="nav-link pdf" href="#f{did}"><span class="tag">Fiche</span>{len(pages)} pages</a>']
        if quiz:
            links.append(f'<a class="nav-link quiz" href="#q{did}"><span class="tag">QCM</span>{esc(quiz.get("label", ""))}</a>')
        links += [f'<a class="nav-link doc" href="#d{did}{x["id"]}"><span class="tag">Doc</span>{esc(x["label"])}</a>' for x in docs]
        nav.append(f'<li class="nav-day" data-day="{did}"><div class="nav-head"><span class="num">{i}</span>'
                   f'<span class="nav-title">{esc(dtitle)}</span><label class="done-box"><input type="checkbox" '
                   f'data-day="{did}" aria-label="Jour {i} terminé"> fait</label></div>{"".join(links)}</li>')

        btns = f'<a class="btn pdf" href="#f{did}">Fiche · {len(pages)} p.</a>'
        if quiz:
            btns += f'<a class="btn quiz" href="#q{did}">{esc(qtxt)}</a>'
        btns += "".join(f'<a class="btn doc" href="#d{did}{x["id"]}">{esc(x["label"])}</a>' for x in docs)
        cards.append(f'<article class="card" data-day="{did}"><div class="card-num">Jour {i}</div>'
                     f'<h3>{esc(dtitle)}</h3><p>{esc(sub)}</p><div class="card-actions">{btns}</div></article>')

        for x in docs:
            dpdf = root / x["pdf"]
            dl = ""
            if dpdf.stat().st_size <= doc_max:
                dl = (f'<a class="btn ghost" download="{esc(dpdf.name)}" href="data:application/pdf;base64,'
                      f'{base64.b64encode(dpdf.read_bytes()).decode("ascii")}">Télécharger le PDF</a>')
            dp = pdf_pages_as_jpeg(dpdf, max_side, quality)
            sections.append(
                f'<section id="d{did}{x["id"]}" class="view" aria-label="{esc(x["label"])}">'
                f'<header class="view-head"><a class="back" href="#home">← Accueil</a>'
                f'<div><div class="kicker">Jour {i} · document original</div><h2>{esc(x["label"])}</h2></div>'
                f'<div class="head-actions">{dl}<a class="btn pdf" href="#f{did}">Fiche visuelle →</a></div></header>'
                f'<div class="pages">{figures(dp, x["label"])}</div></section>')

        nxt = f'<a class="btn quiz" href="#q{did}">Passer au QCM →</a>' if quiz else ""
        sections.append(
            f'<section id="f{did}" class="view" aria-label="Fiche {i}">'
            f'<header class="view-head"><a class="back" href="#home">← Accueil</a>'
            f'<div><div class="kicker">Jour {i} · fiche visuelle</div><h2>{esc(dtitle)}</h2></div>'
            f'<div class="head-actions"><a class="btn ghost" download="{esc(fpdf.name)}" href="data:application/pdf;base64,'
            f'{base64.b64encode(fpdf.read_bytes()).decode("ascii")}">Télécharger le PDF</a>{nxt}</div></header>'
            f'<div class="pages">{figures(pages, "Fiche " + str(i))}</div></section>')

        if quiz:
            n_quiz += 1
            qhtml = (root / quiz["file"]).read_text(encoding="utf-8")
            sections.append(
                f'<section id="q{did}" class="view quiz-view" aria-label="QCM {i}">'
                f'<header class="view-head"><a class="back" href="#home">← Accueil</a>'
                f'<div><div class="kicker">Jour {i} · {esc(qtxt)}</div><h2>{esc(quiz.get("label", dtitle))}</h2></div>'
                f'<div class="head-actions"><a class="btn pdf" href="#f{did}">← Revoir la fiche</a></div></header>'
                f'<iframe class="quiz-frame" title="QCM {esc(quiz.get("label", dtitle))}" loading="lazy" '
                f'srcdoc="{esc(qhtml)}"></iframe></section>')
        print(f"  day {did}: {len(pages)} fiche pages, quiz={'yes' if quiz else 'no'}, docs={len(docs)}", flush=True)

    method = ('<ol class="method"><li><b>Fiche</b> : lis les dessins et les cases jaunes.</li>'
              '<li><b>QCM</b> : réponds sans la fiche, indique ta certitude.</li>'
              '<li><b>COPY</b> : copie le récapitulatif de tes erreurs.</li>'
              '<li><b>RETRY MISSED</b> : refais les ratées jusqu\'à 80 %.</li></ol>') if n_quiz else ""
    lead = cfg.get("lead") or (f'{len(days)} fiches visuelles ({total_pages} pages)'
                               + (f', {n_quiz} QCM' if n_quiz else '') + '. Un jour par fiche, dans l\'ordre.')
    home = (f'<section id="home" class="view home" aria-label="Accueil"><div class="kicker">{esc(kicker)}</div>'
            f'<h1>{esc(title)}</h1><p class="lead">{esc(lead)}</p>{method}'
            f'<div class="progress" aria-live="polite"><div class="bar"><span id="pbar"></span></div>'
            f'<span id="ptext">0 / {len(days)} jours faits</span></div><div class="cards">{"".join(cards)}</div>'
            '<p class="note">Tout est dans ce fichier : aucune autre pièce jointe n\'est nécessaire. '
            'Les QCM ont besoin de JavaScript (Chrome, Edge, Firefox, Safari). '
            'Sur téléphone, si une appli bloque le fichier, ouvre-le dans le navigateur.</p></section>')

    doc = (TEMPLATE.replace("__TITLE__", esc(title)).replace("__KICKER__", esc(kicker))
           .replace("__NAV__", "".join(nav))
           # home LAST: "section:target ~ #home" hides it when another view is open
           .replace("__SECTIONS__", "".join(sections) + home)
           .replace("__STORE_KEY__", store_key).replace("__NDAYS__", str(len(days))))

    # ---- static check: every internal link has a target (srcdoc content excluded) ----
    outer = re.sub(r'srcdoc="[^"]*"', "", doc)
    ids = set(re.findall(r'\sid="([^"]+)"', outer))
    dead = sorted({h for h in re.findall(r'href="#([^"]+)"', outer)} - ids)
    if dead:
        print("FAIL dead links:", ", ".join(dead))
        return 1

    out.write_text(doc, encoding="utf-8")
    mb = out.stat().st_size / 1e6
    print(f"OK {out} {mb:.2f} MB · {len(days)} days · {total_pages} fiche pages · {n_quiz} QCM")
    if mb > 20:
        print("WARN > 20 MB: too big for most mail; lower page_max_side / jpeg_quality or drop heavy docs")
    return 0


TEMPLATE = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
  :root { --ink:#1b1b1b; --muted:#646464; --line:#dcdad3; --paper:#fbfaf6; --white:#fff;
          --yellow:#FFF1A0; --blue:#DDEBF7; --green:#DFF0DA; --side:290px; }
  * { box-sizing:border-box; }
  html { scroll-behavior:smooth; }
  body { margin:0; font:15px/1.45 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; color:var(--ink); background:var(--paper); }
  a { color:inherit; }
  .layout { display:flex; min-height:100vh; }

  /* ---------- barre latérale ---------- */
  aside { width:var(--side); flex:none; background:var(--white); border-right:1px solid var(--line);
          position:sticky; top:0; height:100vh; overflow:auto; }
  .brand { display:block; padding:18px 18px 14px; border-bottom:1px solid var(--line); text-decoration:none; }
  .brand .kicker { margin-bottom:4px; }
  .brand strong { font:700 18px/1.2 Georgia, "Times New Roman", serif; }
  .nav { list-style:none; margin:0; padding:8px 0 24px; }
  .nav-day { padding:8px 14px 10px; border-bottom:1px solid #f0eee8; }
  .nav-head { display:flex; align-items:center; gap:8px; margin-bottom:6px; }
  .num { flex:none; width:26px; height:26px; border-radius:50%; background:var(--ink); color:#fff;
         display:grid; place-items:center; font:700 12px system-ui, sans-serif; }
  .nav-title { font-weight:650; font-size:14px; line-height:1.2; }
  .done-box { margin-left:auto; display:flex; align-items:center; gap:4px; font-size:12px; color:var(--muted); cursor:pointer; white-space:nowrap; }
  .done-box input { width:16px; height:16px; margin:0; cursor:pointer; }
  .nav-day.done .nav-title { text-decoration:line-through; color:var(--muted); }
  .nav-link { display:flex; align-items:center; gap:8px; margin:3px 0 0 34px; padding:7px 10px; border-radius:6px;
              text-decoration:none; border:1px solid transparent; font-size:14px; }
  .nav-link:hover { background:#f4f3ef; }
  .nav-link.active { border-color:var(--ink); background:var(--blue); }
  .tag { font:700 11px/1 system-ui, sans-serif; padding:4px 6px; border:1px solid var(--ink); border-radius:4px; }
  .nav-link.pdf .tag { background:var(--yellow); }
  .nav-link.quiz .tag { background:var(--green); }
  .nav-link.doc .tag { background:#fff; border-style:dashed; }
  .nav-link.doc { font-size:13px; color:var(--muted); }

  /* ---------- vues (navigation CSS pure) ---------- */
  main { flex:1; min-width:0; }
  .view { display:none; }
  .view:target { display:block; }
  #home { display:block; }
  .view:target ~ #home { display:none; }
  .home { max-width:980px; padding:36px 32px 60px; }
  .kicker { font:600 11px/1 system-ui, sans-serif; letter-spacing:.12em; text-transform:uppercase; color:var(--muted); }
  h1 { font:700 36px/1.1 Georgia, "Times New Roman", serif; margin:10px 0 8px; }
  h2 { font:700 22px/1.2 Georgia, "Times New Roman", serif; margin:4px 0 0; }
  h3 { font:700 18px/1.25 Georgia, "Times New Roman", serif; margin:6px 0 6px; }
  .lead { color:var(--muted); margin:0 0 18px; font-size:16px; }
  .method { display:flex; flex-wrap:wrap; gap:8px; padding:0; margin:0 0 20px; list-style:none; counter-reset:m; }
  .method li { counter-increment:m; background:var(--blue); border:1px solid var(--ink); border-radius:6px; padding:7px 11px; font-size:14px; }
  .method li::before { content:counter(m) " · "; font-weight:700; }
  .progress { display:flex; align-items:center; gap:12px; margin:0 0 22px; font-size:14px; color:var(--muted); }
  .progress .bar { flex:1; max-width:360px; height:10px; border:1px solid var(--ink); border-radius:6px; background:#fff; overflow:hidden; }
  .progress .bar span { display:block; height:100%; width:0; background:var(--yellow); transition:width .3s; }
  .cards { display:grid; grid-template-columns:repeat(auto-fill, minmax(280px, 1fr)); gap:14px; }
  .card { background:var(--white); border:1px solid var(--ink); border-radius:10px; padding:16px; display:flex; flex-direction:column; }
  .card.done { background:#f6f6f2; }
  .card.done h3::after { content:" ✓"; color:#2e7d32; }
  .card-num { font:700 12px system-ui, sans-serif; color:var(--muted); text-transform:uppercase; letter-spacing:.08em; }
  .card p { margin:0 0 14px; color:var(--muted); font-size:14px; flex:1; }
  .card-actions { display:flex; flex-wrap:wrap; gap:8px; }
  .btn { display:inline-flex; align-items:center; padding:8px 12px; border:1px solid var(--ink); border-radius:6px;
         text-decoration:none; font-weight:600; font-size:14px; background:#fff; white-space:nowrap; cursor:pointer; }
  .btn.pdf { background:var(--yellow); }
  .btn.quiz { background:var(--green); }
  .btn.ghost { background:#fff; color:var(--ink); }
  .btn.doc { background:#fff; border-style:dashed; font-weight:500; }
  span.btn.ghost { color:var(--muted); border-style:dashed; cursor:default; }
  .btn:hover, .nav-link:focus-visible, .btn:focus-visible { outline:2px solid var(--ink); outline-offset:2px; }
  .note { margin-top:22px; font-size:13px; color:var(--muted); max-width:720px; }

  .view-head { position:sticky; top:0; z-index:2; display:flex; align-items:center; gap:16px; flex-wrap:wrap;
               padding:12px 22px; background:rgba(255,255,255,.96); border-bottom:1px solid var(--line); backdrop-filter:blur(4px); }
  .back { text-decoration:none; font-weight:600; padding:6px 10px; border-radius:6px; border:1px solid var(--line); }
  .back:hover { border-color:var(--ink); }
  .head-actions { margin-left:auto; display:flex; gap:8px; flex-wrap:wrap; }
  .pages { padding:22px; display:flex; flex-direction:column; align-items:center; gap:18px; }
  .page { margin:0; width:100%; max-width:860px; }
  .page img { width:100%; height:auto; display:block; background:#fff; border:1px solid var(--line);
              box-shadow:0 2px 10px rgba(0,0,0,.08); border-radius:3px; }
  .page figcaption { text-align:center; font-size:12px; color:var(--muted); margin-top:6px; }
  .quiz-view:target { display:flex; flex-direction:column; height:100vh; }
  .quiz-frame { flex:1; width:100%; border:0; background:#fff; min-height:600px; }

  /* ---------- téléphone ---------- */
  @media (max-width:820px) {
    .layout { flex-direction:column; }
    aside { position:static; width:100%; height:auto; border-right:0; border-bottom:1px solid var(--line); }
    .nav { display:none; }
    .home { padding:22px 16px 40px; }
    h1 { font-size:28px; }
    .pages { padding:10px; gap:12px; }
    .view-head { padding:10px 12px; }
    .quiz-view:target { height:auto; }
    .quiz-frame { height:85vh; }
  }
</style>
</head>
<body>
<div class="layout">
  <aside>
    <a class="brand" href="#home"><div class="kicker">__KICKER__</div><strong>__TITLE__</strong></a>
    <ul class="nav">__NAV__</ul>
  </aside>
  <main>__SECTIONS__</main>
</div>
<script>
/* Progressive enhancement only: everything stays clickable without this script. */
(function () {
  var KEY = "__STORE_KEY__", N = __NDAYS__, done = {};
  try { done = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) {}
  function save() { try { localStorage.setItem(KEY, JSON.stringify(done)); } catch (e) {} }
  function paint() {
    var n = 0;
    document.querySelectorAll("input[data-day]").forEach(function (cb) {
      var d = cb.getAttribute("data-day"), on = !!done[d];
      cb.checked = on; if (on) n++;
      var li = cb.closest(".nav-day"); if (li) li.classList.toggle("done", on);
      var card = document.querySelector('.card[data-day="' + d + '"]'); if (card) card.classList.toggle("done", on);
    });
    var bar = document.getElementById("pbar"), txt = document.getElementById("ptext");
    if (bar) bar.style.width = (100 * n / N) + "%";
    if (txt) txt.textContent = n + " / " + N + " jours faits";
  }
  document.querySelectorAll("input[data-day]").forEach(function (cb) {
    cb.addEventListener("change", function () { done[cb.getAttribute("data-day")] = cb.checked; save(); paint(); });
  });
  function mark() {
    var h = location.hash || "#home";
    document.querySelectorAll(".nav-link").forEach(function (a) { a.classList.toggle("active", a.getAttribute("href") === h); });
    window.scrollTo(0, 0);
  }
  window.addEventListener("hashchange", mark);
  paint(); mark();
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(build(Path(sys.argv[1]).resolve()))
