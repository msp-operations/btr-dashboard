"""Checks every built page: internal links point to existing files and existing ids.
Run from the repo root: python -I _build/check_links.py"""
import re
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
pages = {p.name: BeautifulSoup(p.read_text(encoding="utf-8"), "html.parser") for p in ROOT.glob("*.html")}
ids = {n: {t["id"] for t in s.find_all(id=True)} for n, s in pages.items()}
bad = 0
for n, s in sorted(pages.items()):
    for a in s.find_all(["a", "link", "script", "img"]):
        u = a.get("href") or a.get("src")
        if not u or re.match(r"(https?:|mailto:|tel:|javascript:)", u):
            continue
        path, _, frag = u.partition("#")
        target = path or n
        if not (ROOT / target).exists():
            print(f"{n}: missing file {u}"); bad += 1; continue
        if frag and target.endswith(".html") and frag not in ids.get(target, set()):
            print(f"{n}: missing anchor {u}"); bad += 1
print("problems:", bad)
