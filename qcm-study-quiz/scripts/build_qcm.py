#!/usr/bin/env python3
"""Build "Billet de Tanger" QCM files from small Python data modules, then validate them.

Usage: python build_qcm.py data1.py [data2.py ...] [--out DIR] [--template FILE]

A data module defines:
    META = {
        "file": "sujet-quiz.html",          # kebab-case output name
        "label": "Sujet · sous-thème",      # title / summary label
        "kicker": "MODULE · 25-26",
        "stamp": "SUJET · TD1",
        "ls_key": "sujet_soustheme_attempts_v1",   # unique per quiz
        "msg80": "...", "msg50": "...", "msg0": "...",
        "seed": 101,                        # fixed seed = reproducible answer positions
    }
    Q = [
        # (topic, question, correct, [wrong1, wrong2(, wrong3)], hint, explanation)
        ("LDD · CREATE", "Question ?", "bonne", ["fausse 1", "fausse 2"], "indice socratique", "règle (piège)"),
    ]
Correct positions are balanced across the options (shuffled with META["seed"]).
Errors stop the build; warnings flag README rules worth a second look.
"""
import argparse
import importlib.util
import json
import random
import re
import shutil
import subprocess
import sys
from pathlib import Path

QUIZ_DIR = Path(r"C:\Users\HP\Documents\SCHOOL\quiz")
OLD_MSG = """  document.getElementById('resMsg').textContent =
    pct >= 80 ? "Locké. Tu peux passer au module suivant." :
    pct >= 50 ? "Shaky. Relis les ratés ci-dessous, puis RETRY MISSED." :
                "À revoir. Relis le cours, puis RETRY MISSED.";"""


def q(s):
    return json.dumps(s, ensure_ascii=False)


def load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.META, mod.Q


def rows_for(meta, raw):
    errors, warns = [], []
    n_opts = {len(w) + 1 for _, _, _, w, _, _ in raw}
    if len(n_opts) != 1 or n_opts - {3, 4}:
        errors.append(f"every question needs the same number of options (3 or 4), got {sorted(n_opts)}")
        return [], errors, warns
    k = n_opts.pop()
    positions = [i % k for i in range(len(raw))]
    random.Random(meta["seed"]).shuffle(positions)
    rows = []
    for i, (topic, text, correct, wrong, hint, exp) in enumerate(raw, 1):
        if correct in wrong or len(set(wrong)) != len(wrong):
            errors.append(f"Q{i}: duplicate option")
        if "</script" in (text + correct + "".join(wrong) + hint + exp).lower():
            errors.append(f"Q{i}: contains </script> (write <\\/script>)")
        if not (hint and exp):
            errors.append(f"Q{i}: hint and explanation are both required")
        if len(correct) >= 4 and correct.lower() in hint.lower():
            warns.append(f"Q{i}: the hint contains the answer «{correct}»")
        opts = list(wrong)
        opts.insert(positions[i - 1], correct)
        rows.append(dict(topic=topic, q=text, opts=opts, a=positions[i - 1], hint=hint, exp=exp))
    topics = {r["topic"] for r in rows}
    if not 4 <= len(topics) <= 8:
        warns.append(f"{len(topics)} topics (README: 4-8 stable topics, the results screen gets busy above 8)")
    return rows, errors, warns


def render(meta, rows, template: str) -> str:
    n = len(rows)
    qjs = "const QUESTIONS = [\n" + ",\n".join(
        "  { topic:%s,\n    q:%s,\n    opts:[%s], a:%d,\n    hint:%s,\n    exp:%s }" % (
            q(r["topic"]), q(r["q"]), ",".join(q(o) for o in r["opts"]), r["a"], q(r["hint"]), q(r["exp"]))
        for r in rows) + "\n];"
    title = "QCM — «%s» (%d questions)" % (meta["label"], n)
    t = template.replace("<title>QCM — «Sujet» (N questions)</title>", "<title>%s</title>" % title)
    t = re.sub(r'<span class="stamp">[^<]*</span>', '<span class="stamp">%s</span>' % meta["stamp"], t, count=1)
    t = re.sub(r'<div class="kicker">[^<]*</div>', '<div class="kicker">%s</div>' % meta["kicker"], t, count=1)
    t = t.replace("<h1>QCM — «Sujet» (N questions)</h1>", "<h1>%s</h1>" % title)
    t, k = re.subn(r"const QUESTIONS = \[.*?\n\];\n\nconst LS_KEY", lambda m: qjs + "\n\nconst LS_KEY", t, count=1, flags=re.S)
    assert k == 1, "template: QUESTIONS block not found"
    t = re.sub(r'const LS_KEY = "[^"]*";', 'const LS_KEY = "%s";' % meta["ls_key"], t, count=1)
    assert OLD_MSG in t, "template: resMsg block not found"
    t = t.replace(OLD_MSG, OLD_MSG.replace("Locké. Tu peux passer au module suivant.", meta["msg80"])
                  .replace("Shaky. Relis les ratés ci-dessous, puis RETRY MISSED.", meta["msg50"])
                  .replace("À revoir. Relis le cours, puis RETRY MISSED.", meta["msg0"]), 1)
    t, k = re.subn(r"lines\.push\(`QCM «Sujet» — ", lambda m: "lines.push(`QCM «%s» — " % meta["label"], t, count=1)
    assert k == 1, "template: buildSummary line not found"
    return t


def check_html(html: str, n: int, k: int):
    errors = []
    scripts = re.findall(r"<script>([\s\S]*?)</script>", html)
    if len(scripts) != 1:
        errors.append(f"expected 1 <script> block, found {len(scripts)} (a stray </script> in a string?)")
    if not re.search(r"Sûr|Mitigé|Deviné", html):
        errors.append("certainty bar (Sûr / Mitigé / Deviné) missing from template")
    if scripts and shutil.which("node"):
        probe = ("const t=require('fs').readFileSync(0,'utf8');new Function(t);"
                 "const Q=new Function('return '+t.match(/const QUESTIONS = (\\[[\\s\\S]*?\\n\\]);/)[1])();"
                 "console.log(JSON.stringify({n:Q.length,bad:Q.filter(x=>!(x.a>=0&&x.a<x.opts.length&&x.hint&&x.exp)).length}))")
        r = subprocess.run(["node", "-e", probe], input=scripts[0], capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            errors.append("JS does not parse: " + r.stderr.strip().splitlines()[-1][:160])
        else:
            res = json.loads(r.stdout)
            if res["n"] != n or res["bad"]:
                errors.append(f"JS check: {res['n']} questions parsed, {res['bad']} malformed")
    return errors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("data", nargs="+")
    ap.add_argument("--out", default=str(QUIZ_DIR))
    ap.add_argument("--template", default=str(QUIZ_DIR / "template-billet-tanger.html"))
    a = ap.parse_args()
    template = Path(a.template).read_text(encoding="utf-8")
    out_dir = Path(a.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    failed, keys = 0, set()
    for d in a.data:
        meta, raw = load(Path(d).resolve())
        rows, errors, warns = rows_for(meta, raw)
        if meta["ls_key"] in keys:
            errors.append(f"LS_KEY {meta['ls_key']} reused in this batch")
        keys.add(meta["ls_key"])
        html = ""
        if not errors:
            html = render(meta, rows, template)
            errors += check_html(html, len(rows), len(rows[0]["opts"]))
        if errors:
            failed += 1
            print(f"FAIL {meta.get('file')}")
            for e in errors:
                print("   error:", e)
            for w in warns:
                print("   warn:", w)
            continue
        (out_dir / meta["file"]).write_text(html, encoding="utf-8")
        pos = [sum(r["a"] == i for r in rows) for i in range(len(rows[0]["opts"]))]
        print(f"OK   {meta['file']:38s} {len(rows)} q · positions {pos} · topics {len({r['topic'] for r in rows})}")
        for w in warns:
            print("   warn:", w)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
