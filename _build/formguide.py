"""One-time: show "How to Fill Out the External Agreement" open, as a field-by-field list.
Words are not changed: the collapsed <details> becomes a <div class="formguide"> with the same
heading, and each "<strong>Field:</strong> text" item gets a wrapper so the field and what to
fill in line up in two columns. Fixed values get data-copy (a Copy button is added by site.js).
Run once from the repo root:  python -I _build/formguide.py
"""
from pathlib import Path

from bs4 import BeautifulSoup, NavigableString

F = Path(__file__).resolve().parent / "content" / "before-you-start.html"
raw = F.read_text(encoding="utf-8")
head, body = raw.split("</script>\n", 1)
soup = BeautifulSoup(body, "html.parser")
if soup.select_one(".formguide"):
    raise SystemExit("already done")

COPY = {"Institution:", "Faculty/Department:", "Address:", "Telephone Number:", "Email:", "Course Code:", "Number of ECTS:"}

det = next(d for d in soup.find_all("details") if d.summary and "How to Fill Out the External Agreement" in d.summary.get_text())
box = soup.new_tag("div", attrs={"class": "formguide", "id": "external-agreement"})
h = soup.new_tag("h3")
h.string = det.summary.get_text(strip=True)
box.append(h)
det.summary.decompose()
for child in list(det.children):
    box.append(child.extract())
acc = det.parent
det.replace_with(box)
if acc is not None and acc.name == "div" and "acc" in (acc.get("class") or []) and not acc.get_text(strip=True).replace(box.get_text(strip=True), ""):
    acc.unwrap()

section1 = True
for ul in box.find_all("ul"):
    prev = ul.find_previous_sibling("h4")
    in_s1 = prev is not None and prev.get_text(strip=True).startswith("Section 1")
    for li in ul.find_all("li", recursive=False):
        first = li.contents[0] if li.contents else None
        if getattr(first, "name", None) == "strong":
            label = first.get_text(strip=True)
            rest = soup.new_tag("span", attrs={"class": "val"})
            for node in list(li.contents[1:]):
                rest.append(node.extract())
            if rest.contents and isinstance(rest.contents[0], NavigableString):
                rest.contents[0].replace_with(rest.contents[0].lstrip())
            li.append(" ")
            li.append(rest)
            first["class"] = "field"
            if label in COPY and (in_s1 or label in {"Course Code:", "Number of ECTS:"}):
                li["data-copy"] = rest.get_text(strip=True)
            ul["class"] = "fields"

F.write_text(head + "</script>\n" + str(soup), encoding="utf-8")
print("ok", len(box.select("li[data-copy]")), "copy fields")
