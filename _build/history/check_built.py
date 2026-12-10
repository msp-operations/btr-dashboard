"""Every word of each content file must appear in its built page (catches text the build drops).
Run from the repo root: python -I _build/check_built.py"""
import re
from collections import Counter
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent.parent
for f in sorted((Path(__file__).resolve().parent / "content").glob("*.html")):
    name = "february-cohort-2027" if f.stem == "cohort-blocks" else f.stem
    raw = re.sub(r'<script type="application/json" id="meta">.*?</script>', "", f.read_text(encoding="utf-8"), flags=re.S)
    raw = re.sub(r"<script>.*?</script>", "", raw, flags=re.S)
    want = Counter(re.findall(r"\w+", BeautifulSoup(raw, "html.parser").get_text(" ").lower()))
    page = BeautifulSoup((ROOT / f"{name}.html").read_text(encoding="utf-8"), "html.parser")
    for t in page(["script", "style"]):
        t.decompose()
    have = Counter(re.findall(r"\w+", page.get_text(" ").lower()))
    lost = want - have
    print(f"{f.stem:26s} words {sum(want.values()):5d}  missing in built page {sum(lost.values()):3d} {' '.join(list(lost)[:12])}")
