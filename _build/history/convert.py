"""One-time conversion of the old msp-btr.nl pages (read from the `main` branch) into clean
content fragments in _build/content/. Text is carried over word for word; only the building
blocks change (see the mapping below). After this, _build/content/*.html is the source and
build.py turns it into the site.

Run from the repo root:  python -I _build/convert.py
"""
import json
import re
import subprocess
from pathlib import Path

from bs4 import BeautifulSoup, Comment, NavigableString, Tag

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_build" / "content"
OUT.mkdir(parents=True, exist_ok=True)


def old(name):
    """The page as it is on main (the live site)."""
    raw = subprocess.run(["git", "show", f"main:{name}"], cwd=ROOT, capture_output=True, check=True).stdout
    return BeautifulSoup(raw.decode("utf-8"), "html.parser")


def slug(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:48] or "section"


def text(el):
    return re.sub(r"\s+", " ", el.get_text(" ", strip=True)) if el else ""


EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐✅❌✔✖️]")

NOTE = {"info-box", "success-box", "highlight-box", "alert-info", "alert-success", "timeline-note", "intro-card",
        "deadline-box", "grading-box", "contact-box", "note-box", "hero-info-box"}
RULE = {"warning-box", "alert-warning", "danger-box"}
ITEMS = {"feature-grid", "resource-grid", "contact-grid", "office-grid", "contact-person-grid", "location-options",
         "supervisor-comparison", "criteria-grid", "three-col-grid", "two-col-grid", "platform-grid", "stats-grid",
         "deadline-grid", "info-details", "cohorts"}
ITEM = {"feature-box", "resource-card", "contact-card", "office-card", "contact-person", "location-card",
        "supervisor-card", "criteria-card", "platform-card", "stat-box", "deadline-item", "structure-card",
        "info-item", "grade-item", "cohort"}
PAIR = {"comparison-table", "comparison-grid"}
DROP = {"toggle-icon", "accordion-icon", "card-arrow", "info-icon", "feature-icon", "location-icon", "person-icon",
        "step-number", "checklist-checkbox", "progress-steps", "quick-nav", "view-details", "card-divider",
        "card-icon", "chip-count", "easter-egg", "game-container", "breadcrumb", "category-icon", "question-icon",
        "modal-close", "close-modal", "ico"}
BTN = {"btn", "btn-primary", "btn-secondary", "btn-outline", "cta-button", "platform-link-btn", "card-link"}


def has(el, names):
    return bool(set(el.get("class", [])) & names)


def transform(root, soup):
    """Rewrite the building blocks inside root, in place."""
    for c in root.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()
    for el in root.find_all(["svg", "script", "style", "canvas"]):
        el.decompose()
    for el in root.find_all(True):
        if el.attrs is None:
            continue
        if has(el, DROP):
            el.decompose()
    for el in root.find_all(True):
        if el.attrs is None:
            continue
        for a in ("style", "onclick", "data-step", "data-target"):
            el.attrs.pop(a, None)

    # accordions -> details/summary
    for item in root.select(".accordion-item"):
        head = item.select_one(".accordion-header")
        body = item.select_one(".accordion-body") or item.select_one(".accordion-content")
        d = soup.new_tag("details")
        s = soup.new_tag("summary")
        s.string = text(head)
        d.append(s)
        if body:
            for ch in list(body.children):
                d.append(ch.extract())
        item.replace_with(d)
    for acc in root.select(".accordion"):
        acc.attrs = {"class": ["acc"]}

    # steps -> ol.steps
    for box in root.select(".steps, .process-steps"):
        ol = soup.new_tag("ol", attrs={"class": "steps"})
        for st in box.find_all(class_=["step", "process-step"], recursive=False):
            li = soup.new_tag("li")
            content = st.select_one(".step-content") or st
            for ch in list(content.children):
                li.append(ch.extract())
            ol.append(li)
        box.replace_with(ol)

    # checklist items -> ul.check
    for item in root.select(".checklist-item"):
        prev = item.find_previous_sibling()
        if prev is not None and prev.name == "ul" and "check" in prev.get("class", []):
            ul = prev
        else:
            ul = soup.new_tag("ul", attrs={"class": "check"})
            item.insert_before(ul)
        li = soup.new_tag("li")
        for ch in list(item.children):
            li.append(ch.extract())
        ul.append(li)
        item.decompose()

    # do / don't
    for box in root.find_all(class_=list(PAIR)):
        box.attrs = {"class": ["pair"]}
        for card in box.find_all(class_="comparison-card", recursive=False):
            kind = [c for c in card.get("class", []) if c in ("do", "dont", "included", "excluded")]
            card.attrs = {"class": ["half"] + kind}

    for el in root.find_all(class_=list(NOTE)):
        el.attrs = {"class": ["note"]}
    for el in root.find_all(class_=list(RULE)):
        el.attrs = {"class": ["note", "rule"]}
    for el in root.find_all(class_=list(ITEMS)):
        el.attrs = {"class": ["items"]}
    for el in root.find_all(class_=list(ITEM)):
        el.attrs = {"class": ["item"]}
    for el in root.find_all("table"):
        el.attrs = {"class": ["tbl"]}
    for el in root.find_all("a"):
        if has(el, BTN):
            primary = has(el, {"btn-primary", "cta-button", "platform-link-btn"})
            el.attrs = {k: v for k, v in el.attrs.items() if k in ("href", "target", "rel")}
            el["class"] = ["btn"] if primary else ["btn", "ghost"]
        else:
            el.attrs = {k: v for k, v in el.attrs.items() if k in ("href", "target", "rel", "id")}
    for el in root.find_all(["h1", "h2", "h3", "h4", "h5", "summary", "strong", "span", "p", "li"]):
        for s in el.find_all(string=True):
            if EMOJI.search(s):
                s.replace_with(EMOJI.sub("", s).replace("  ", " "))

    # unwrap every other div/span that has no meaning of its own
    keep_div = {"note", "rule", "items", "item", "pair", "half", "do", "dont", "included", "excluded", "acc"}
    for el in root.find_all(["div", "span"]):
        if el.attrs is None:
            continue
        cls = set(el.get("class", []))
        if el.name == "div" and cls & keep_div:
            el.attrs = {"class": [c for c in el["class"] if c in keep_div]}
            continue
        el.unwrap()
    for el in root.find_all(True):
        if el.attrs is None:
            continue
        if el.name in ("ul", "ol") and "class" in el.attrs:
            el["class"] = [c for c in el["class"] if c in ("steps", "check", "checklist")]
            if el["class"] == ["checklist"]:
                el["class"] = ["check"]
            if not el["class"]:
                del el["class"]
        elif el.name not in ("div", "table", "a", "ol", "ul") and "class" in el.attrs:
            del el["class"]
    # tidy leading strong in notes: "Purpose:" -> lead
    for n in root.select("div.note"):
        first = next((c for c in n.children if isinstance(c, Tag) or str(c).strip()), None)
        if isinstance(first, Tag) and first.name == "strong":
            first["class"] = ["lead"]
    return root


def hero(soup):
    h1 = soup.find("h1")
    title = text(h1)
    lede = ""
    sec = h1.find_parent("section") if h1 else None
    if sec:
        p = sec.find("p")
        lede = text(p)
    stats = [(text(i.select_one(".stat-number")), text(i.select_one(".stat-label")))
             for i in soup.select(".stat-item, .stat-box") if i.select_one(".stat-number")]
    return title, lede, stats


def sections_from_cards(wrapper, soup):
    """section-card accordions -> open <section id><h2> blocks."""
    out = []
    for card in wrapper.find_all("section", class_="section-card"):
        h2 = card.find("h2")
        title = text(h2)
        sid = card.get("id") or slug(title)
        inner = card.select_one(".section-inner") or card.select_one(".section-content") or card
        sec = soup.new_tag("section", attrs={"id": sid})
        h = soup.new_tag("h2")
        h.string = title
        sec.append(h)
        for ch in list(inner.children):
            if isinstance(ch, Tag) and ch.select_one(".section-header") is None and "section-header" in ch.get("class", []):
                continue
            sec.append(ch.extract())
        out.append(sec)
    return out


def sections_from_h2(container, soup):
    """A long page with h2 headings -> one <section> per h2."""
    out, cur = [], None
    for ch in list(container.children):
        if isinstance(ch, Tag) and ch.name == "h2":
            cur = soup.new_tag("section", attrs={"id": slug(text(ch))})
            out.append(cur)
        if cur is None:
            cur = soup.new_tag("section", attrs={"id": "intro"})
            out.append(cur)
        cur.append(ch.extract())
    return out


def write(name, meta, sections, soup):
    frag = BeautifulSoup("", "html.parser")
    for s in sections:
        transform(s, soup)
        frag.append(s)
    html = str(frag)
    html = re.sub(r"\n\s*\n+", "\n", html)
    head = "<script type=\"application/json\" id=\"meta\">" + json.dumps(meta, ensure_ascii=False, indent=1) + "</script>\n"
    (OUT / f"{name}.html").write_text(head + html, encoding="utf-8")
    words = len(re.findall(r"\w+", BeautifulSoup(html, "html.parser").get_text(" ")))
    print(f"{name:28s} {len(sections):3d} sections {words:6d} words")


# ------------------------------------------------------------------ guide pages
def guide(name):
    soup = old(name + ".html")
    title, lede, stats = hero(soup)
    wrap = soup.select_one(".content-wrapper")
    secs = sections_from_cards(wrap, soup)
    write(name, {"title": title, "lede": lede, "glance": stats}, secs, soup)


def supervisor_page(name):
    soup = old(name + ".html")
    title, lede, stats = hero(soup)
    secs = []
    for card in soup.select(".content-wrapper > .info-card"):
        for st in card.select(".stats-grid"):
            st.decompose()
        secs += sections_from_h2(card, soup)
    contact = soup.select_one(".contact-box")
    if contact:
        sec = soup.new_tag("section", attrs={"id": "contact"})
        sec.append(contact.extract())
        secs.append(sec)
    write(name, {"title": title, "lede": lede, "glance": stats}, secs, soup)


def before_you_start():
    soup = old("before-you-start.html")
    title, lede, _ = hero(soup)
    cont = soup.select_one(".container")
    secs = []
    # the four pop-ups become the first sections, in the order of their cards
    about = soup.new_tag("section", attrs={"id": "general-info"})
    h = soup.new_tag("h2"); h.string = "General BTR information"; about.append(h)
    for mid in ("what-is-btr-modal", "where-btr-modal", "whos-who-modal", "supervisors-modal"):
        m = soup.find(id=mid)
        h3 = soup.new_tag("h3", attrs={"id": mid.replace("-modal", "")})
        h3.string = text(m.select_one(".modal-header h2"))
        about.append(h3)
        body = m.select_one(".modal-body")
        for hh in body.find_all("h3"):
            hh.name = "h4"
        for ch in list(body.children):
            about.append(ch.extract())
    secs.append(about)
    # option cards that reveal text -> subsections
    reveal = {"showEligibility": "elig-", "showLocation": "loc-"}
    for grid in cont.select(".option-grid"):
        for card in grid.select(".option-card"):
            m = re.search(r"(showEligibility|showLocation|show\w+)\('([^']+)'\)", card.get("onclick", ""))
            target = soup.find(id=(reveal.get(m.group(1), "") + m.group(2))) if m else None
            if not target:
                continue
            h3 = soup.new_tag("h3", attrs={"id": target["id"]})
            h3.string = text(card.find("h4")) + (": " + text(card.find("p")) if card.find("p") else "")
            target.insert_before(h3)
            target.attrs = {}
            target.unwrap()
        grid.decompose()
    for sec in cont.select("div.section"):
        if sec.find_parent(class_="info-modal") or sec.select_one(".info-cards-grid") or sec.select_one(".progress-steps"):
            continue
        h2 = sec.find("h2")
        if not h2:
            continue
        new = soup.new_tag("section", attrs={"id": sec.get("id") or slug(text(h2))})
        for ch in list(sec.children):
            new.append(ch.extract())
        secs.append(new)
    write("before-you-start", {"title": title, "lede": lede, "glance": []}, secs, soup)


def rubrics():
    soup = old("rubrics.html")
    title, lede, _ = hero(soup)
    intro = soup.select_one(".intro-card")
    overview = []
    for card in soup.select(".rubric-card"):
        key = [c for c in card["class"] if c != "rubric-card"][0]
        stats = {text(s.select_one(".card-stat-label")): text(s.select_one(".card-stat-value")) for s in card.select(".card-stat")}
        overview.append({"id": key, "title": text(card.find("h3")), "sub": text(card.select_one(".card-subtitle")), "stats": stats})
    secs = []
    if intro:
        s = soup.new_tag("section", attrs={"id": "intro"}); s.append(intro.extract()); secs.append(s)
    for m in soup.select(".rubric-modal"):
        key = m["id"].replace("modal-", "")
        sec = soup.new_tag("section", attrs={"id": key})
        h = soup.new_tag("h2"); h.string = text(m.select_one(".modal-header-section h2")); sec.append(h)
        sub = m.select_one(".modal-subtitle")
        if sub:
            p = soup.new_tag("p", attrs={"class": "sub"}); p.string = text(sub); sec.append(p)
        body = m.select_one(".modal-body")
        # grade-level runs under each criterion -> a table
        for h4 in body.find_all("h4"):
            levels = []
            sib = h4.find_next_sibling()
            while sib is not None and isinstance(sib, Tag) and "grade-level" in sib.get("class", []):
                levels.append(sib)
                sib = sib.find_next_sibling()
            if not levels:
                continue
            tbl = soup.new_tag("table", attrs={"class": "tbl rubric"})
            for lv in levels:
                tr = soup.new_tag("tr")
                st = lv.find("strong")
                th = soup.new_tag("th"); th.string = text(st).rstrip(":") if st else ""
                if st:
                    st.decompose()
                td = soup.new_tag("td"); td.string = text(lv)
                tr.append(th); tr.append(td); tbl.append(tr)
                lv.decompose()
            h4.insert_after(tbl)
        for ch in list(body.children):
            sec.append(ch.extract())
        secs.append(sec)
    write("rubrics", {"title": title, "lede": lede, "glance": [], "overview": overview}, secs, soup)


def faq():
    soup = old("faq.html")
    head = soup.select_one(".page-header")
    title, lede = text(head.find("h1")), text(head.find("p"))
    secs = []
    for cat in soup.select(".faq-category"):
        sec = soup.new_tag("section", attrs={"id": cat["id"], "class": "faqcat"})
        h = soup.new_tag("h2"); h.string = re.sub(r"^\d+\s*·\s*", "", text(cat.find("h2"))); sec.append(h)
        for item in cat.select(".faq-item"):
            d = soup.new_tag("details", attrs={"class": "q"})
            s = soup.new_tag("summary"); s.string = text(item.select_one(".faq-question h3")); d.append(s)
            ans = item.select_one(".faq-answer-content")
            for ch in list(ans.children):
                d.append(ch.extract())
            sec.append(d)
        secs.append(sec)
    footer = soup.select_one("footer p")
    write("faq", {"title": title, "lede": lede, "glance": [], "footer": text(footer)}, secs, soup)


def cohort_page():
    """The two cohort pages share their text; keep the September one's blocks for the home page."""
    soup = old("february-cohort-2027.html")
    keep = {}
    hero_p = soup.select_one(".hero p, .hero-text p")
    keep["intro"] = text(hero_p)
    plat = soup.select_one(".platform-section") or soup.select_one(".platform-grid")
    secs = []
    if plat:
        if plat.name == "section":
            s = plat.extract()
            s.attrs = {"id": "platforms"}
        else:
            s = soup.new_tag("section", attrs={"id": "platforms"})
            s.append(plat.extract())
        secs.append(s)
    write("cohort-blocks", {"title": "cohort", "lede": keep["intro"], "glance": []}, secs, soup)


# ------------------------------------------------------------------ the two tool pages
def tool_page(name, keep_selectors):
    """browse-projects and submit-project: their markup, ids, field names and script are kept
    exactly (the office's projects-data.js and the Formspree form depend on them). Only the
    header, hero, footer, old <style> and decorative icons go; site.css styles the rest."""
    soup = old(name + ".html")
    h1 = soup.select_one(".hero h1")
    lede = soup.select_one(".hero p")
    parts = []
    for sel in keep_selectors:
        for el in soup.select(sel):
            for svg in el.find_all("svg"):
                svg.decompose()
            for ico in el.select(".ico"):
                if not ico.get("id"):
                    ico.decompose()
            for c in el.find_all(string=lambda s: isinstance(s, Comment)):
                c.extract()
            parts.append(str(el))
    script = [s for s in soup.find_all("script") if not s.get("src") and "gtag(" not in s.text][-1]
    meta = {"title": text(h1), "lede": text(lede)}
    head = "<script type=\"application/json\" id=\"meta\">" + json.dumps(meta, ensure_ascii=False, indent=1) + "</script>\n"
    body = "\n".join(parts) + "\n<!--SCRIPT-->\n<script>" + script.string + "</script>\n"
    (OUT / f"{name}.html").write_text(head + body, encoding="utf-8")
    print(f"{name:28s} kept {len(parts)} blocks + script ({len(script.string)} chars)")


if __name__ == "__main__":
    for g in ("writing-the-proposal", "writing-the-thesis", "btr-video"):
        guide(g)
    for s in ("supervisor-btr-overview", "supervisor-role", "internal-advisor-role"):
        supervisor_page(s)
    before_you_start()
    rubrics()
    faq()
    cohort_page()
    tool_page("browse-projects", [".disclaimer-inner > div", "main", "#overlay", "#modal"])
    tool_page("submit-project", ["main", "#info-overlay", "#info-modal"])
