"""The SHARED parts of every page of msp-btr.nl: <head>, top bar, tab row, banner and footer.

You only need this file when you change something that is the same on all pages
(a link in the top bar or footer, a tab, the browser title of a page). Then run, from the repo root:

    python -I _build/build.py

It opens every page, keeps the page's own part (between the "THIS PAGE'S OWN PART" markers)
exactly as it is, and rewrites the shared parts around it. Then check:

    python -I _build/check_links.py

To change the TEXT of a page you do not need this file: open the page (e.g. writing-the-proposal.html)
and edit between the markers. Dates are kept in btr-cohorts.js, projects in projects-data.js.
"""
import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GA = "G-KJ51G48F42"   # Google Analytics
MAIL = "msp-btr@maastrichtuniversity.nl"
COLLENT = "https://collent-fsemsp.maastrichtuniversity.nl/FSE_MSP/Account/Login?ReturnUrl=%2fFSE_MSP%2fHome%2fDashboard"
CANVAS = "https://canvas.maastrichtuniversity.nl/"
INTRANET = "https://intranet.maastrichtuniversity.nl/en/msp-students"

# Every page: browser title, description (for search engines), and its place in the site:
#   area   "student" or "supervisor" (which tab row and top-bar links it gets)
#   tab    which tab is underlined
#   cohort a fixed cohort (cohort home pages and key-dates pages); otherwise the visitor's choice
#   kind   what site.js treats it as (home / keydates / projects); defaults to the page name
PAGES = {
    "index": ("Bachelor Thesis Research - Maastricht Science Programme", "BTR Dashboard for Maastricht Science Programme students. Access your Bachelor Thesis Research timeline, resources, guidelines, and cohort information.",
              dict(tab="home", kind="home")),
    "september-cohort-2026": ("September 2026 cohort - Bachelor Thesis Research - MSP", "September 2026 BTR cohort dashboard. Access your timeline, deadlines, platform guides, and resources for your Bachelor Thesis Research project.",
                              dict(tab="home", cohort="sep-2026", kind="home")),
    "february-cohort-2027": ("February 2027 cohort - Bachelor Thesis Research - MSP", "February 2027 BTR cohort dashboard. Access your timeline, deadlines, platform guides, and resources for your Bachelor Thesis Research project.",
                             dict(tab="home", cohort="feb-2027", kind="home")),
    "before-you-start": ("Before you start - Bachelor Thesis Research - MSP", "Essential information before starting your BTR at Maastricht Science Programme. Requirements, structure, supervisor selection, and preparation checklist.",
                         dict(tab="before-you-start")),
    "writing-the-proposal": ("Writing the proposal - Bachelor Thesis Research - MSP", "Guidelines for writing your BTR research proposal at MSP. Structure, formatting, assessment criteria, and tips for a successful proposal submission.",
                             dict(tab="writing-the-proposal")),
    "writing-the-thesis": ("Writing the thesis - Bachelor Thesis Research - MSP", "Guidelines for writing your BTR thesis at Maastricht Science Programme. Structure, formatting, referencing, submission requirements, and grading criteria.",
                           dict(tab="writing-the-thesis")),
    "btr-video": ("The BTR video - Bachelor Thesis Research - MSP", "Guidelines for creating your BTR video presentation at MSP. Format requirements, recording tips, submission process, and assessment criteria.",
                  dict(tab="btr-video")),
    "rubrics": ("Grading and rubrics - Bachelor Thesis Research - MSP", "BTR assessment rubrics for all components: research proposal, practical work, written thesis and video. Detailed grading criteria and standards.",
                dict(tab="rubrics")),
    "timeline-september": ("Key dates, September 2026 cohort - Bachelor Thesis Research - MSP", "Complete BTR timeline for the September 2026 cohort. Key dates, milestones, submission deadlines, and important events throughout your research semester.",
                           dict(tab="keydates", cohort="sep-2026", kind="keydates")),
    "timeline-february": ("Key dates, February 2027 cohort - Bachelor Thesis Research - MSP", "Complete BTR timeline for the February 2027 cohort. Key dates, milestones, submission deadlines, and important events throughout your research semester.",
                          dict(tab="keydates", cohort="feb-2027", kind="keydates")),
    "faq": ("FAQ - Bachelor Thesis Research - MSP", "Frequently asked questions about the Bachelor Thesis Research at Maastricht Science Programme. Answers on eligibility, the Request to Start, proposal, practical work, thesis, video, grades, graduation, going abroad and extensions.",
            dict()),
    "browse-projects": ("Browse BTR projects - Maastricht Science Programme", "Browse Bachelor Thesis Research projects offered by Maastricht Science Programme supervisors and partner institutions. Filter by discipline, type, and topic.",
                        dict(kind="projects")),
    "supervisors": ("For supervisors - Bachelor Thesis Research - MSP", "Information portal for BTR research supervisors at Maastricht Science Programme. Access guidelines, submission tools, and student supervision resources.",
                    dict(area="supervisor", tab="supervisors")),
    "supervisor-btr-overview": ("What is the BTR? - For supervisors - MSP", "Overview of the Bachelor Thesis Research programme for supervisors. BTR structure, assessment components, timeline, and academic standards at MSP.",
                                dict(area="supervisor", tab="supervisor-btr-overview")),
    "supervisor-role": ("Research Supervisor role - Bachelor Thesis Research - MSP", "Guide to the BTR research supervisor role at MSP. Responsibilities, expectations, meeting schedules, and how to support students effectively.",
                        dict(area="supervisor", tab="supervisor-role")),
    "internal-advisor-role": ("Internal Advisor role - Bachelor Thesis Research - MSP", "Guide to the BTR Internal Advisor role at MSP. Quality safeguarding, what you grade, the progress meeting, and grading deadlines.",
                              dict(area="supervisor", tab="internal-advisor-role")),
    "submit-project": ("Propose a BTR project - Maastricht Science Programme", "Submit a Bachelor Thesis Research (BTR) project proposal for students of the Maastricht Science Programme.",
                       dict(area="supervisor", tab="submit-project")),
    "404": ("Page not found - Bachelor Thesis Research - MSP", "Page not found. Return to the BTR Dashboard to find information about your Bachelor Thesis Research at Maastricht Science Programme.",
            dict()),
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

START = "<!-- ===== THIS PAGE'S OWN PART: START ====="
END = "<!-- ===== THIS PAGE'S OWN PART: END ===== -->"
GUIDE = START + """
     Everything between this line and the END line belongs to this page only:
     its title, its text and its side boxes. Edit it here, directly.
     - Keep the HTML tags (<p>, <li>, <section> ...) and change the words between them.
     - Dates: do not type them in. They come from btr-cohorts.js (one file for all pages).
     - Top bar, tabs and footer are the same on every page: change those in _build/build.py.
     - Look (colours, spacing): site.css.
     ============================================================== -->
"""


def page(name, own):
    """A whole page: the shared parts around the page's own part."""
    title, desc, place = PAGES[name]
    area = place.get("area", "student")
    tab, cohort, kind = place.get("tab"), place.get("cohort"), place.get("kind", name)
    attrs = f' data-page="{kind}"' + (f' data-cohort="{cohort}"' if cohort else "")
    tabs = STUDENT_TABS if area == "student" else SUPERVISOR_TABS
    tabrow = "".join(
        f'<a href="{href}"' + (" data-keydates" if key == "keydates" else "")
        + (' aria-current="page"' if key == tab else "") + f">{label}</a>"
        for key, href, label in tabs)
    if area == "student":
        tabrow += '<a class="tab-s" href="browse-projects.html">Projects</a><a class="tab-s" href="faq.html">FAQ</a>'
        links = ('<a href="browse-projects.html">Projects</a><a href="faq.html" class="hide-s">FAQ</a>'
                 '<a href="supervisors.html" class="hide-s">For supervisors</a>')
        pick = '<label class="cohort-pick"><span>Your cohort</span><select id="cohort-switch" aria-label="Your cohort"></select></label>'
        banner = '<div class="banner" id="due-banner" hidden><div class="wrap"></div></div>\n'
        who, home = "For students", "index.html"
    else:
        links = f'<a href="index.html">For students</a><a href="mailto:{MAIL}" class="hide-s">Contact</a>'
        pick = banner = ""
        who, home = "For supervisors and internal advisors", "supervisors.html"
    return f"""<!doctype html>
<!-- msp-btr.nl: to change the text of this page, scroll down to "THIS PAGE'S OWN PART".
     The parts above and below it are shared by all pages and come from _build/build.py. -->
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
    <a class="brand" href="{home}"><img src="assets/seal.png" alt="" width="40" height="40"><span><b>Bachelor Thesis Research</b><small>Maastricht Science Programme</small></span></a>
    <form class="search" action="faq.html" role="search"><input name="q" type="search" placeholder="Search the BTR FAQ" aria-label="Search the BTR FAQ"><button type="submit" aria-label="Search">{SEARCH_ICON}</button></form>
    <nav class="toplinks" aria-label="Site">{links}{pick}</nav>
  </div>
</header>
<nav class="tabs" aria-label="{who}"><div class="wrap">{tabrow}</div></nav>
{banner}
{GUIDE}
{own.strip()}

{END}
{footer()}
<script src="btr-cohorts.js"></script>
<script src="site.js"></script>
</body>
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


def own_part(name):
    """The page's own part, read from the page file as it is now."""
    text = (ROOT / f"{name}.html").read_text(encoding="utf-8")
    i, j = text.find(START), text.find(END)
    if i < 0 or j < 0:
        sys.exit(f"{name}.html: the THIS PAGE'S OWN PART markers are missing; put them back before building.")
    body = text[i:j]
    return body[body.index("-->") + 3:]


def refresh():
    for name in PAGES:
        (ROOT / f"{name}.html").write_text(page(name, own_part(name)), encoding="utf-8", newline="\n")
    print("shared parts refreshed on", len(PAGES), "pages")


if __name__ == "__main__":
    refresh()
