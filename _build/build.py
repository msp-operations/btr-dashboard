"""Builds every page of msp-btr.nl from _build/content/*.html and the templates below.

    python -I _build/build.py          (from the repo root)

- Text lives in _build/content/<page>.html (made once from the old site by convert.py; edit it there).
- Dates live in btr-cohorts.js only; the pages read them in the browser.
- Header, tab row, side boxes and footer live here, so a change is made once.
The built .html files are committed, so GitHub Pages needs no build step.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "_build" / "content"
GA = "G-KJ51G48F42"
MAIL = "msp-btr@maastrichtuniversity.nl"
COLLENT = "https://collent-fsemsp.maastrichtuniversity.nl/FSE_MSP/Account/Login?ReturnUrl=%2fFSE_MSP%2fHome%2fDashboard"
CANVAS = "https://canvas.maastrichtuniversity.nl/"
INTRANET = "https://intranet.maastrichtuniversity.nl/en/msp-students"

# page -> (browser title, description); descriptions are the old pages' own
PAGES = {
    "index": ("Bachelor Thesis Research - Maastricht Science Programme", "BTR Dashboard for Maastricht Science Programme students. Access your Bachelor Thesis Research timeline, resources, guidelines, and cohort information."),
    "september-cohort-2026": ("September 2026 cohort - Bachelor Thesis Research - MSP", "September 2026 BTR cohort dashboard. Access your timeline, deadlines, platform guides, and resources for your Bachelor Thesis Research project."),
    "february-cohort-2027": ("February 2027 cohort - Bachelor Thesis Research - MSP", "February 2027 BTR cohort dashboard. Access your timeline, deadlines, platform guides, and resources for your Bachelor Thesis Research project."),
    "before-you-start": ("Before you start - Bachelor Thesis Research - MSP", "Essential information before starting your BTR at Maastricht Science Programme. Requirements, structure, supervisor selection, and preparation checklist."),
    "writing-the-proposal": ("Writing the proposal - Bachelor Thesis Research - MSP", "Guidelines for writing your BTR research proposal at MSP. Structure, formatting, assessment criteria, and tips for a successful proposal submission."),
    "writing-the-thesis": ("Writing the thesis - Bachelor Thesis Research - MSP", "Guidelines for writing your BTR thesis at Maastricht Science Programme. Structure, formatting, referencing, submission requirements, and grading criteria."),
    "btr-video": ("The BTR video - Bachelor Thesis Research - MSP", "Guidelines for creating your BTR video presentation at MSP. Format requirements, recording tips, submission process, and assessment criteria."),
    "rubrics": ("Grading and rubrics - Bachelor Thesis Research - MSP", "BTR assessment rubrics for all components: research proposal, practical work, written thesis and video. Detailed grading criteria and standards."),
    "timeline-september": ("Key dates, September 2026 cohort - Bachelor Thesis Research - MSP", "Complete BTR timeline for the September 2026 cohort. Key dates, milestones, submission deadlines, and important events throughout your research semester."),
    "timeline-february": ("Key dates, February 2027 cohort - Bachelor Thesis Research - MSP", "Complete BTR timeline for the February 2027 cohort. Key dates, milestones, submission deadlines, and important events throughout your research semester."),
    "faq": ("FAQ - Bachelor Thesis Research - MSP", "Frequently asked questions about the Bachelor Thesis Research at Maastricht Science Programme. Answers on eligibility, the Request to Start, proposal, practical work, thesis, video, grades, graduation, going abroad and extensions."),
    "browse-projects": ("Browse BTR projects - Maastricht Science Programme", "Browse Bachelor Thesis Research projects offered by Maastricht Science Programme supervisors and partner institutions. Filter by discipline, type, and topic."),
    "supervisors": ("For supervisors - Bachelor Thesis Research - MSP", "Information portal for BTR research supervisors at Maastricht Science Programme. Access guidelines, submission tools, and student supervision resources."),
    "supervisor-btr-overview": ("What is the BTR? - For supervisors - MSP", "Overview of the Bachelor Thesis Research programme for supervisors. BTR structure, assessment components, timeline, and academic standards at MSP."),
    "supervisor-role": ("Research Supervisor role - Bachelor Thesis Research - MSP", "Guide to the BTR research supervisor role at MSP. Responsibilities, expectations, meeting schedules, and how to support students effectively."),
    "internal-advisor-role": ("Internal Advisor role - Bachelor Thesis Research - MSP", "Guide to the BTR Internal Advisor role at MSP. Quality safeguarding, what you grade, the progress meeting, and grading deadlines."),
    "submit-project": ("Propose a BTR project - Maastricht Science Programme", "Submit a Bachelor Thesis Research (BTR) project proposal for students of the Maastricht Science Programme."),
    "404": ("Page not found - Bachelor Thesis Research - MSP", "Page not found. Return to the BTR Dashboard to find information about your Bachelor Thesis Research at Maastricht Science Programme."),
}

STUDENT_TABS = [
    ("home", "index.html", "Home"),
    ("before-you-start", "before-you-start.html", "Before you start"),
    ("writing-the-proposal", "writing-the-proposal.html", "Proposal"),
    ("writing-the-thesis", "writing-the-thesis.html", "Thesis"),
    ("btr-video", "btr-video.html", "Video"),
    ("rubrics", "rubrics.html", "Grading"),
    ("keydates", "timeline-september.html", "Key dates"),
]
SUPERVISOR_TABS = [
    ("supervisors", "supervisors.html", "Overview"),
    ("supervisor-btr-overview", "supervisor-btr-overview.html", "What is the BTR?"),
    ("supervisor-role", "supervisor-role.html", "Research Supervisor"),
    ("internal-advisor-role", "internal-advisor-role.html", "Internal Advisor"),
    ("submit-project", "submit-project.html", "Propose a project"),
]

e = html.escape
SEARCH_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>'


# ------------------------------------------------------------------ shared parts
def load(name):
    raw = (CONTENT / f"{name}.html").read_text(encoding="utf-8")
    m = re.match(r'<script type="application/json" id="meta">(.*?)</script>\n?', raw, re.S)
    meta = json.loads(m.group(1)) if m else {}
    body = raw[m.end():] if m else raw
    # tables scroll sideways on a phone instead of widening the page
    body = re.sub(r'(<table class="tbl[^"]*">.*?</table>)', r'<div class="tablewrap">\1</div>', body, flags=re.S)
    return meta, body


def page(name, body, *, area="student", tab=None, cohort=None, kind=None, scripts=""):
    title, desc = PAGES[name]
    attrs = f' data-page="{kind or name}"' + (f' data-cohort="{cohort}"' if cohort else "")
    tabs = STUDENT_TABS if area == "student" else SUPERVISOR_TABS
    tabrow = "".join(
        f'<a href="{href}"' + (' data-keydates' if key == "keydates" else "")
        + (' aria-current="page"' if key == tab else "") + f">{label}</a>"
        for key, href, label in tabs)
    if area == "student":
        tabrow += '<a class="tab-s" href="browse-projects.html">Projects</a><a class="tab-s" href="faq.html">FAQ</a>'

    who = "For students" if area == "student" else "For supervisors and internal advisors"
    if area == "student":
        links = '<a href="browse-projects.html">Projects</a><a href="faq.html" class="hide-s">FAQ</a><a href="supervisors.html" class="hide-s">For supervisors</a>'
        pick = '<label class="cohort-pick"><span>Your cohort</span><select id="cohort-switch" aria-label="Your cohort"></select></label>'
    else:
        links = '<a href="index.html">For students</a><a href="mailto:' + MAIL + '" class="hide-s">Contact</a>'
        pick = ""
    banner = '<div class="banner" id="due-banner" hidden><div class="wrap"></div></div>\n' if area == "student" else ""
    return f"""<!doctype html>
<!-- Built by _build/build.py: edit _build/content/{name}.html or the template in build.py, then run the build. -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<script async src="https://www.googletagmanager.com/gtag/js?id={GA}"></script>
<script>window.dataLayer = window.dataLayer || []; function gtag(){{dataLayer.push(arguments);}} gtag('js', new Date()); gtag('config', '{GA}');</script>
<link rel="icon" type="image/png" href="assets/seal.png">
<link rel="apple-touch-icon" href="assets/seal.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="site.css">
</head>
<body{attrs}>
<a class="skip" href="#main">Skip to content</a>
<header class="topbar">
  <div class="wrap">
    <a class="brand" href="{'index.html' if area == 'student' else 'supervisors.html'}"><img src="assets/seal.png" alt="" width="40" height="40"><span><b>Bachelor Thesis Research</b><small>Maastricht Science Programme</small></span></a>
    <form class="search" action="faq.html" role="search"><input name="q" type="search" placeholder="Search the BTR FAQ" aria-label="Search the BTR FAQ"><button type="submit" aria-label="Search">{SEARCH_ICON}</button></form>
    <nav class="toplinks" aria-label="Site">{links}{pick}</nav>
  </div>
</header>
<nav class="tabs" aria-label="{who}"><div class="wrap">{tabrow}</div></nav>
{banner}{body}
{footer()}
<script src="btr-cohorts.js"></script>
<script src="site.js"></script>
{scripts}</body>
</html>
"""


def footer():
    return f"""<footer class="footer">
  <div class="wrap">
    <div class="brandf"><img src="assets/seal-white.png" alt="" width="44" height="44"><div><b>Bachelor Thesis Research</b>Maastricht Science Programme<br>Faculty of Science and Engineering<br><a href="mailto:{MAIL}">{MAIL}</a></div></div>
    <div><h2>Students</h2><ul><li><a href="before-you-start.html">Before you start</a></li><li><a href="browse-projects.html">Browse projects</a></li><li><a href="faq.html">FAQ</a></li><li><a href="rubrics.html">Grading and rubrics</a></li></ul></div>
    <div><h2>Supervisors</h2><ul><li><a href="supervisor-role.html">Research Supervisor</a></li><li><a href="internal-advisor-role.html">Internal Advisor</a></li><li><a href="submit-project.html">Propose a project</a></li></ul></div>
    <div><h2>Systems</h2><ul><li><a href="{COLLENT}" target="_blank" rel="noopener">Collent</a></li><li><a href="{CANVAS}" target="_blank" rel="noopener">Canvas</a></li><li><a href="{INTRANET}" target="_blank" rel="noopener">MSP intranet</a></li></ul></div>
    <p class="legal">© Maastricht University - Faculty of Science and Engineering</p>
  </div>
</footer>"""


def pagehead(title, lede="", *, crumbs=None, extra="", glance=None):
    c = ""
    if crumbs:
        c = '<p class="crumbs">' + '<span>›</span>'.join(f'<a href="{h}">{e(t)}</a>' if h else e(t) for t, h in crumbs) + "</p>"
    g = ""
    if glance:
        g = '<div class="glance">' + "".join(f"<div><b>{e(v)}</b><span>{e(k)}</span></div>" for v, k in glance) + "</div>"
    l = f'<p class="lede">{e(lede)}</p>' if lede else ""
    return f'<header class="pagehead"><div class="wrap">{c}<h1>{e(title)}</h1>{l}{extra}{g}</div></header>'


def sections_of(fragment):
    """(id, heading) of every top-level section, for the 'On this page' list."""
    return re.findall(r'<section[^>]*\bid="([^"]+)"[^>]*>\s*<h2>(.*?)</h2>', fragment, re.S)


def onpage(fragment):
    items = "".join(f'<li><a href="#{i}">{h}</a></li>' for i, h in sections_of(fragment))
    return f'<div class="box onpagebox"><h3>On this page</h3><ul class="onpage">{items}</ul></div>'


def write(name, text):
    (ROOT / f"{name}.html").write_text(text, encoding="utf-8")


# ------------------------------------------------------------------ programme pages (guides)
GUIDE_SIDE = {
    "writing-the-proposal": ("proposal,proposal-grades", "rubrics.html#proposal", "Proposal rubric"),
    "writing-the-thesis": ("thesis,final-grades", "rubrics.html#final-thesis", "Thesis rubric"),
    "btr-video": ("video,final-grades", "rubrics.html#video", "Video rubric"),
}


def dates_box(ids):
    return (f'<div class="box"><h3>Your dates</h3><p class="muted" style="margin-top:-8px"><span data-cohort-name>your</span> cohort</p>'
            f'<ul class="datelist" data-dates="{ids}"><li>Turn on JavaScript to see the dates, or see the BTR Canvas front page.</li></ul>'
            f'<p style="margin:12px 0 0"><a data-keydates href="timeline-september.html">All key dates</a></p></div>')


def guide(name):
    meta, frag = load(name)
    ids, rubric, rlabel = GUIDE_SIDE[name]
    side = (dates_box(ids)
            + f'<div class="box tint"><h3>Submit</h3><p>All BTR work is submitted in Collent.</p>'
              f'<a class="btn" href="{COLLENT}" target="_blank" rel="noopener">Open Collent</a>'
              f'<p style="margin:12px 0 0"><a href="{rubric}">{rlabel}</a></p></div>'
            + onpage(frag))
    body = (pagehead(meta["title"], meta.get("lede", ""), glance=meta.get("glance"))
            + f'<main id="main" class="wrap layout"><article class="content">{frag}</article><aside class="side">{side}</aside></main>')
    write(name, page(name, body, tab=name))


def before_you_start():
    name = "before-you-start"
    meta, frag = load(name)
    # The five steps form the journey (site.js shows one step at a time and the chosen path);
    # the reference sections (general information, FAQ, contact) follow under it.
    first = frag.index('<section class="step"')
    last = frag.index("</section>", frag.index('id="what-next"')) + len("</section>")
    before, steps, after = frag[:first], frag[first:last], frag[last:]
    labels = re.findall(r'<section class="step" data-label="([^"]+)" data-step="(\d)" id="([^"]+)"', steps)
    stepper = "".join(f'<li><a href="#{sid}"><b>{n}</b><span>{e(lab)}</span></a></li>' for lab, n, sid in labels)
    journey = (f'<div class="journey" id="journey"><ol class="stepper" aria-label="Your steps">{stepper}</ol>'
               f'<div class="steps-body">{steps}</div></div>')
    intro = ('<p class="journey-intro">Work through the five steps below. Your answers are only saved in this browser. '
             'New to the BTR? Read the <a href="#general-info">General BTR information</a> first.</p>')
    frag = intro + journey + before + after
    side = ('<div class="box" data-journey-summary><h3>Your path</h3>'
            '<ol class="pathlist">' + "".join(f'<li><a href="#{sid}">{e(lab)}</a></li>' for lab, n, sid in labels) + "</ol></div>"
            '<div class="box"><h3>Request to Start deadlines</h3><ul class="datelist" data-rts><li>See step 4.</li></ul></div>'
            '<div class="box tint"><h3>Also on this page</h3><ul class="onpage">'
            '<li><a href="#general-info">General BTR information</a></li><li><a href="#faq">Frequently Asked Questions</a></li>'
            '<li><a href="#contact-support">Contact &amp; Support</a></li></ul>'
            '<p style="margin:12px 0 0"><a href="browse-projects.html">Browse projects</a></p></div>')
    body = (pagehead(meta["title"], meta.get("lede", ""))
            + f'<main id="main" class="wrap layout journeypage"><article class="content">{frag}</article><aside class="side">{side}</aside></main>')
    write(name, page(name, body, tab=name, scripts='<script src="journey.js"></script>\n'))


def supervisor_guide(name):
    meta, frag = load(name)
    label = PAGES[name][0].split(" - ")[0]
    side = ('<div class="box"><h3>Grading deadlines</h3><div data-grading><p>See the cohort sections below.</p></div>'
            '<p style="margin:12px 0 0"><a href="rubrics.html">All rubrics</a></p></div>'
            f'<div class="box tint"><h3>Questions?</h3><p>The BTR Office: <a href="mailto:{MAIL}">{MAIL}</a></p></div>'
            + onpage(frag))
    body = (pagehead(meta["title"], meta.get("lede", ""), crumbs=[("For supervisors", "supervisors.html"), (label, None)], glance=meta.get("glance"))
            + f'<main id="main" class="wrap layout"><article class="content">{frag}</article><aside class="side">{side}</aside></main>')
    write(name, page(name, body, area="supervisor", tab=name))


# ------------------------------------------------------------------ grades page
def rubrics():
    meta, frag = load("rubrics")
    rows = ""
    for o in meta["overview"]:
        s = dict(o["stats"])
        weight = s.pop("Grade Weight", "")
        who = s.pop("Assessors", "")
        pts = s.pop("Total Points", "")
        other = "; ".join(f"{k}: {v}" for k, v in s.items())
        rows += (f'<tr><th><a href="#{o["id"]}">{e(o["title"])}</a><small>{e(o["sub"])}</small></th>'
                 f"<td>{e(weight)}</td><td>{e(who)}</td><td>{e(pts)}</td><td>{e(other)}</td></tr>")
    overview = ('<section id="overview"><h2>How your BTR is graded</h2><div class="tablewrap"><table class="tbl weights">'
                "<thead><tr><th>Part</th><th>Weight</th><th>Assessed by</th><th>Points</th><th>Also</th></tr></thead>"
                f"<tbody>{rows}</tbody></table></div><p class=\"muted\">RS = Research Supervisor, IA = Internal Advisor.</p></section>")
    frag = overview + frag
    side = (onpage(frag)
            + '<div class="box tint"><h3>Grades</h3><p>Grades, rubrics and feedback are published in Canvas.</p>'
              '<a data-keydates href="timeline-september.html">When grades are published</a></div>')
    body = (pagehead(meta["title"], meta.get("lede", ""))
            + f'<main id="main" class="wrap layout"><article class="content">{frag}</article><aside class="side">{side}</aside></main>')
    write("rubrics", page("rubrics", body, tab="rubrics"))


# ------------------------------------------------------------------ key dates
def keydates(name, cohort, cname):
    note = ('<div class="note"><p><strong>These dates and the BTR Canvas front page are authoritative.</strong> '
            'Collent also sends automatic system emails; ignore any deadlines or "grade within 3 days" messages in those.</p></div>')
    table = ('<div class="tablewrap"><table class="tbl kd" id="keydates"><thead><tr><th>Date</th><th>Type</th><th>What happens</th></tr></thead>'
             '<tbody><tr><td colspan="3">Turn on JavaScript to see the dates, or see the BTR Canvas front page.</td></tr></tbody></table></div>')
    other = "timeline-february.html" if cohort == "sep-2026" else "timeline-september.html"
    oname = "February 2027" if cohort == "sep-2026" else "September 2026"
    side = (f'<div class="box"><h3>Other cohort</h3><p><a href="{other}">Key dates, {oname} cohort</a></p></div>'
            '<div class="box tint"><h3>Guides per stage</h3><ul><li><a href="before-you-start.html">Before you start</a></li>'
            '<li><a href="writing-the-proposal.html">Proposal</a></li><li><a href="writing-the-thesis.html">Thesis</a></li>'
            '<li><a href="btr-video.html">Video</a></li><li><a href="rubrics.html">Grading</a></li></ul></div>')
    body = (pagehead(f"Key dates: {cname} cohort", f"Important submission dates and grade publication days for the {cname} cohort",
                     extra=f'<p class="meta"><span><strong>Home page of this cohort:</strong> <a href="{"september-cohort-2026" if cohort == "sep-2026" else "february-cohort-2027"}.html">{cname}</a></span></p>')
            + f'<main id="main" class="wrap layout"><article class="content">{note}{table}</article><aside class="side">{side}</aside></main>')
    write(name, page(name, body, tab="keydates", cohort=cohort, kind="keydates"))


# ------------------------------------------------------------------ course home
def task(kind, title, href=None, note="", date=None, ext=False):
    t = f'<a href="{href}"' + (' target="_blank" rel="noopener"' if ext else "") + f">{e(title)}</a>" if href else f"<b>{e(title)}</b>"
    small = f"<small>{e(note)}</small>" if note else ""
    when = ""
    attrs = ""
    if date:
        when = f'<span class="when"><b data-d="{date}" data-f="short"></b><small data-d="{date}" data-f="when"></small></span>'
        attrs = ' data-when=""' + (" data-optional" if date == "rts" else "")
    cls = ' class="due"' if kind == "Submit" else ""
    return f"<li{cls}{attrs}><span class=\"type\">{kind}</span><span class=\"t\">{t}{small}</span>{when}</li>"


STAGES = [
    ("before", "Before you start", "rts", [
        task("Guide", "Before you start", "before-you-start.html", "Requirements, structure, supervisor selection, and preparation checklist."),
        task("Projects", "Browse projects", "browse-projects.html", "Projects offered by MSP supervisors and partner institutions. Filter by discipline, type of work and topic."),
        task("Submit", "Request to Start, in Collent", COLLENT, "", "rts", ext=True),
        task("FAQ", "Before You Start", "faq.html#cat-before"),
    ]),
    ("proposal", "Proposal", "proposal-grades", [
        task("Guide", "Proposal Guidelines", "writing-the-proposal.html", "Learn how to write a strong research proposal. Understand formatting requirements, structure, content expectations, and submission procedures."),
        task("Submit", "Research Proposal, in Collent", COLLENT, "", "proposal", ext=True),
        task("Rubric", "Research Proposal (15%)", "rubrics.html#proposal"),
        task("Grades", "Proposal grades published", None, "In Canvas, with rubric and feedback.", "proposal-grades"),
    ]),
    ("practical", "Practical work", "midterm-grades", [
        task("Rubric", "Midterm Practical Grade (15%)", "rubrics.html#midterm"),
        task("Rubric", "Final Practical Grade (35%)", "rubrics.html#final-practical"),
        task("FAQ", "The Practical Work", "faq.html#cat-practical"),
        task("Grades", "Midterm grades published", None, "In Canvas.", "midterm-grades"),
    ]),
    ("thesis", "Thesis", "thesis", [
        task("Guide", "Thesis Guidelines", "writing-the-thesis.html", "Comprehensive guide to writing your final thesis. Covers structure, formatting, citation styles, and how to present your research findings effectively."),
        task("Submit", "Final Thesis, in Collent", COLLENT, "", "thesis", ext=True),
        task("Rubric", "Written Thesis (25%)", "rubrics.html#final-thesis"),
    ]),
    ("video", "Video and peer review", "video", [
        task("Guide", "Video Guidelines", "btr-video.html", "Create a professional video presentation of your research. Learn about technical requirements, content structure, and best practices for your BTR video."),
        task("Submit", "Video and peer review, in Collent", COLLENT, "", "video", ext=True),
        task("Rubric", "Video Presentation (10%)", "rubrics.html#video"),
    ]),
    ("grades", "Grades and graduation", "graduation", [
        task("Grades", "Final grades published", None, "Thesis, final practical and video, in Canvas.", "final-grades"),
        task("Date", "Graduation date", None, "Official graduation date (not ceremony date).", "graduation"),
        task("FAQ", "Grades & Graduation", "faq.html#cat-grades"),
    ]),
]


def course_home(name, cohort=None):
    meta, frag = load("cohort-blocks")
    nav = "".join(f'<li><a href="#stage-{sid}"><b><span>{i}</span></b>{e(t)}</a></li>' for i, (sid, t, _, _) in enumerate(STAGES, 1))
    stages = "".join(
        f'<section class="stage" id="stage-{sid}" data-stage-end="{end}"><div class="stage-head"><div><small>Stage {i}</small><h2>{e(t)}</h2></div>'
        f'<span class="state now">Now</span><span class="state done">Done</span></div><ul class="tasks">{"".join(items)}</ul></section>'
        for i, (sid, t, end, items) in enumerate(STAGES, 1))
    welcome = ('<div class="welcome" id="about"><h2>Your Final Academic Challenge</h2><p>The BTR prepares you for real-world scientific research with strict deadlines, '
               "full project responsibility, and the independence needed for a research master's programme or science career.</p></div>")
    # the platforms block, as an open section under the stages
    platforms = frag
    side = ('<div class="box"><h3>Coming up</h3><p class="muted" style="margin-top:-8px"><span data-cohort-name></span> cohort</p>'
            '<ol class="nextlist" data-next="4"><li>Turn on JavaScript to see the dates.</li></ol>'
            '<p style="margin:12px 0 0"><a data-keydates href="timeline-september.html">All key dates</a></p></div>'
            f'<div class="box tint"><h3>Systems</h3><p>Collent to submit, Canvas for grades and announcements, the intranet for the additional module form.</p>'
            f'<p style="margin:0"><a href="{COLLENT}" target="_blank" rel="noopener">Collent</a> · <a href="{CANVAS}" target="_blank" rel="noopener">Canvas</a> · <a href="{INTRANET}" target="_blank" rel="noopener">Intranet</a></p></div>'
            '<div class="box"><h3>Frequently Asked Questions</h3><p>Find answers to common questions about the BTR process, requirements, deadlines, and policies. '
            'Get clarity on eligibility, location options, and more.</p><a class="btn ghost" href="faq.html">Read the FAQ</a></div>')
    extra = ('<p class="meta"><span><strong>Cohort</strong> <span data-cohort-name>' + (e(cohort_name(cohort)) if cohort else "") + '</span></span>'
             '<span><strong>Timeline</strong> <span data-d="start" data-f="dmy"></span> to <span data-d="graduation" data-f="dmy"></span></span>'
             '<span><strong>30</strong> ECTS Credits, full semester project</span></p>'
             '<div class="actions"><a class="btn" data-keydates href="timeline-september.html">View key dates</a>'
             '<a class="btn ghost" href="before-you-start.html">Before you start</a></div>')
    body = (pagehead("Bachelor Thesis Research", meta["lede"], extra=extra)
            + f'<main id="main" class="wrap layout three"><nav class="stage-nav" aria-label="Stages"><h2>Stages</h2><ol>{nav}</ol></nav>'
              f'<div class="home-main">{welcome}<div class="stages" id="resources">{stages}</div><div class="content">{platforms}</div></div><aside class="side">{side}</aside></main>')
    write(name, page(name, body, tab="home", cohort=cohort, kind="home"))


def cohort_name(k):
    return {"sep-2026": "September 2026", "feb-2027": "February 2027"}[k]


# ------------------------------------------------------------------ FAQ (help centre)
def faq():
    meta, frag = load("faq")
    cats = sections_of(frag)
    topics = "".join(f'<li><a href="#{i}">{h}</a></li>' for i, h in cats)
    search = ('<div class="helpsearch"><input id="faq-q" type="search" placeholder="Search the questions, e.g. extension, abroad, word count" '
              'aria-label="Search the FAQ"></div><p class="faqcount" id="faq-count" aria-live="polite"></p>')
    more = meta.get("footer", "").replace(MAIL, f'<a href="mailto:{MAIL}?subject=FAQ%20Question">{MAIL}</a>')
    side = (f'<div class="box stickybox"><h3>Topics</h3><ul class="onpage">{topics}</ul></div>'
            f'<div class="box tint"><h3>More questions?</h3><p>{more}</p></div>')
    body = (pagehead(meta["title"], meta.get("lede", ""), extra=search)
            + f'<main id="main" class="wrap layout"><article class="content">{frag}</article><aside class="side">{side}</aside></main>')
    write("faq", page("faq", body))


# ------------------------------------------------------------------ supervisors landing
def supervisors():
    roles = [
        ("supervisor-role.html", "What is my role as Research Supervisor?", "Responsibilities, expectations, and guidelines for supervising BTR students"),
        ("internal-advisor-role.html", "What is my role as Internal Advisor?", "Quality safeguarding, what you grade, the progress meeting, and deadlines"),
        ("supervisor-btr-overview.html", "What is the BTR?", "Overview of the Bachelor Thesis Research trajectory, timeline, and requirements"),
        ("submit-project.html", "I have a BTR project I would like to share", "Submit research opportunities and projects for potential BTR students"),
    ]
    lis = "".join(f'<li><a href="{h}"><b>{e(t)}</b><span>{e(d)}</span><i aria-hidden="true">›</i></a></li>' for h, t, d in roles)
    side = ('<div class="box"><h3>Grading deadlines</h3><div data-grading><p>Turn on JavaScript to see the deadlines.</p></div></div>'
            f'<div class="box tint"><h3>Questions?</h3><p>Contact <a href="mailto:{MAIL}">{MAIL}</a></p></div>')
    body = (pagehead("BTR Supervisors", "Resources and information for Research Supervisors and Internal Advisors guiding students through their Bachelor Thesis Research trajectory.")
            + f'<main id="main" class="wrap layout"><div class="content"><ul class="roles">{lis}</ul></div><aside class="side">{side}</aside></main>')
    write("supervisors", page("supervisors", body, area="supervisor", tab="supervisors"))


# ------------------------------------------------------------------ the two tool pages
def browse_projects():
    meta, raw = load("browse-projects")
    markup, script = raw.split("<!--SCRIPT-->")
    disclaimer, rest = markup.split("</div>", 1)
    disclaimer = disclaimer.replace("<div>", "", 1)
    rest = rest.replace("<main>", '<div class="wrap catalogue">', 1).replace("</main>", "</div>", 1)
    body = (pagehead("Browse BTR projects", meta["lede"], extra=f'<div class="note rule" style="max-width:820px;margin-top:20px"><p>{disclaimer}</p></div>')
            + f'<main id="main">{rest}</main>')
    write("browse-projects", page("browse-projects", body, kind="projects",
                                  scripts='<script src="projects-data.js"></script>\n' + script.strip() + "\n"))


def submit_project():
    meta, raw = load("submit-project")
    markup, script = raw.split("<!--SCRIPT-->")
    markup = markup.replace("<main>", '<main id="main" class="wrap layout formpage">', 1)
    markup = markup.replace("<aside>", '<aside class="side"><div class="box"><h3>Information for supervisors</h3>', 1).replace("</aside>", "</div></aside>", 1)
    extra = '<div class="actions"><a class="btn" href="#submit">Start submission</a></div>'
    body = pagehead(meta["title"], meta["lede"], crumbs=[("For supervisors", "supervisors.html"), ("Propose a BTR project", None)], extra=extra) + markup
    write("submit-project", page("submit-project", body, area="supervisor", tab="submit-project", scripts=script.strip() + "\n"))


def not_found():
    body = (pagehead("Page not found", "The page you're looking for doesn't exist or has been moved. Head back to the BTR Dashboard to find what you need.",
                     extra='<div class="actions"><a class="btn" href="index.html">Back to the BTR home page</a><a class="btn ghost" href="faq.html">Search the FAQ</a></div>')
            + '<main id="main" class="wrap layout single"><p>Questions? Contact <a href="mailto:' + MAIL + '">' + MAIL + "</a></p></main>")
    write("404", page("404", body))


if __name__ == "__main__":
    course_home("index")
    course_home("september-cohort-2026", "sep-2026")
    course_home("february-cohort-2027", "feb-2027")
    before_you_start()
    for g in GUIDE_SIDE:
        guide(g)
    rubrics()
    keydates("timeline-september", "sep-2026", "September 2026")
    keydates("timeline-february", "feb-2027", "February 2027")
    faq()
    browse_projects()
    supervisors()
    for s in ("supervisor-btr-overview", "supervisor-role", "internal-advisor-role"):
        supervisor_guide(s)
    submit_project()
    not_found()
    print("built", len(PAGES), "pages")
