"""Compare words per page: old page on main (content area only) vs converted fragment."""
import re, subprocess, sys
from collections import Counter
from pathlib import Path
from bs4 import BeautifulSoup
ROOT = Path(__file__).resolve().parent.parent
def words(t): return re.findall(r"[A-Za-z0-9€%]+(?:['’.-][A-Za-z0-9]+)*", t)
def old_words(name):
    s = BeautifulSoup(subprocess.run(["git","show",f"main:{name}.html"],cwd=ROOT,capture_output=True).stdout.decode(), "html.parser")
    for el in s.select("header, footer, nav, script, style, .breadcrumb, .quick-nav, .progress-steps, .game-container, .easter-egg, .faq-nav, .controls, .search-box, .modal-close, .close-modal, .toggle-icon, .question-icon, .card-arrow"):
        el.decompose()
    return words(s.get_text(" "))
def new_words(name):
    s = BeautifulSoup((ROOT/"_build"/"content"/f"{name}.html").read_text(encoding="utf-8"), "html.parser")
    meta = s.find(id="meta"); import json; m = json.loads(meta.string); meta.decompose()
    extra = " ".join([m.get("title",""), m.get("lede","")] + [a+" "+b for a,b in m.get("glance",[])])
    for o in m.get("overview",[]): extra += " "+o["title"]+" "+o["sub"]+" "+" ".join(k+" "+v for k,v in o["stats"].items())
    return words(s.get_text(" ")+" "+extra+" "+m.get("footer",""))
for name in sys.argv[1:]:
    a, b = Counter(old_words(name)), Counter(new_words(name))
    lost = a - b
    print(f"{name:26s} old {sum(a.values()):5d}  new {sum(b.values()):5d}  lost {sum(lost.values()):4d}: {' '.join(w for w,_ in lost.most_common(40))}")
