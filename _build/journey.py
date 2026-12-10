"""One-time restructure of _build/content/before-you-start.html into the step-by-step journey.

- Steps 1-5 (eligibility ... what-next) become <section class="step">.
- In step 1 and step 3 the options become radio choices (the old option-card texts) and each
  option's text is wrapped in <div class="path"> so the page can show only the chosen path.
Text is not changed: only wrappers are added. Run once from the repo root:
    python -I _build/journey.py
"""
from pathlib import Path

from bs4 import BeautifulSoup, Tag

F = Path(__file__).resolve().parent / "content" / "before-you-start.html"
raw = F.read_text(encoding="utf-8")
head, body = raw.split("</script>\n", 1)
soup = BeautifulSoup(body, "html.parser")
if soup.select_one("section.step"):
    raise SystemExit("already restructured")

STEPS = [("eligibility", "Check Eligibility"), ("finding-supervisor", "Find Supervisor"),
         ("location", "External Agreement (if needed)"), ("request-to-start", "Request to Start"),
         ("what-next", "Begin BTR")]

CHOICES = {
    "eligibility": ("ects", "How many ECTS credits do you have?", [
        ("150plus", "150+ ECTS", "I have completed 150 or more credits"),
        ("145-149", "145-149 ECTS", "I have between 145 and 149 credits"),
        ("below145", "Below 145 ECTS", "I have fewer than 145 credits")], "elig-"),
    "location": ("place", "Choose Your BTR Location Type:", [
        ("external", "External BTR", "Outside UM partner institutions"),
        ("internal", "Internal BTR", "MSP or UM partner institutions")], "loc-"),
}


def wrap_paths(sec, prefix):
    """Every h3 whose id starts with prefix starts a path; it runs until the next such h3."""
    heads = [h for h in sec.find_all("h3", recursive=False) if (h.get("id") or "").startswith(prefix)]
    for h in heads:
        div = soup.new_tag("div", attrs={"class": "path", "id": h["id"], "data-path": h["id"][len(prefix):]})
        del h["id"]
        h["class"] = "path-title"
        h.insert_before(div)
        node = h
        while node is not None:
            nxt = node.next_sibling
            div.append(node.extract())
            if isinstance(nxt, Tag) and nxt.name == "h3" and (nxt.get("id") or "").startswith(prefix):
                break
            node = nxt


for n, (sid, label) in enumerate(STEPS, 1):
    sec = soup.find("section", id=sid)
    sec["class"] = "step"
    sec["data-step"] = str(n)
    sec["data-label"] = label
    if sid in CHOICES:
        name, question, opts, prefix = CHOICES[sid]
        wrap_paths(sec, prefix)
        q = sec.find("h3", string=lambda s: s and s.strip() == question)
        fs = soup.new_tag("fieldset", attrs={"class": "choices", "data-choice": name})
        lg = soup.new_tag("legend")
        lg.string = question
        fs.append(lg)
        for val, title, sub in opts:
            lab = soup.new_tag("label", attrs={"class": "choice"})
            inp = soup.new_tag("input", attrs={"type": "radio", "name": name, "value": val})
            b = soup.new_tag("b"); b.string = title
            s = soup.new_tag("span"); s.string = sub
            lab.extend([inp, b, s])
            fs.append(lab)
        q.replace_with(fs)

# the location step: the question sits after the "Important Distinction" note; keep that order
F.write_text(head + "</script>\n" + str(soup), encoding="utf-8")
print("ok:", len(soup.select("section.step")), "steps,", len(soup.select("div.path")), "paths")
