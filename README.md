# msp-btr.nl

The website of the Bachelor Thesis Research (BTR) of the Maastricht Science Programme.
GitHub Pages serves the `main` branch at msp-btr.nl (see `CNAME`). Plain HTML, CSS and JavaScript:
what is in the repo is what the site shows. No build step is needed to change text.

## Where to change what

| What | Where |
|---|---|
| Text on a page | The page itself, e.g. `writing-the-proposal.html`. Open it and scroll to `THIS PAGE'S OWN PART: START`; edit between that line and `THIS PAGE'S OWN PART: END`. Save, done. |
| A date (deadline, grades, graduation, supervisor grading deadline) | `btr-cohorts.js`, nothing else. Every page reads its dates from there. Never type a date into a page. |
| A new project in the catalogue | `projects-data.js` (instructions at the top of that file). |
| Look (colours, spacing, fonts) | `site.css`. |
| The Before you start steps (which step follows which answer) | `journey.js`. The texts of the steps are in `before-you-start.html`. |
| Top bar, tabs, footer, browser title of a page (the same on every page) | `_build/build.py`, then run it (below). |

The page and file names match the tabs: Home = `index.html`, Before you start = `before-you-start.html`,
Proposal = `writing-the-proposal.html`, Thesis = `writing-the-thesis.html`, Video = `btr-video.html`,
Grading = `rubrics.html`, Key dates = `timeline-september.html` / `timeline-february.html`,
FAQ = `faq.html`, Projects = `browse-projects.html`. Supervisor pages: `supervisors.html`,
`supervisor-btr-overview.html`, `supervisor-role.html`, `internal-advisor-role.html`, `submit-project.html`.

Tip: in the page file, search (Ctrl+F) for a sentence you see on the website to land on it.

## Editing a page: what to keep

- Change the words between the tags; keep the tags themselves (`<p>`, `<li>`, `<h2>`, `<section id="...">`).
- An `id="..."` is the target of a link (e.g. `faq.html#cat-grades`). Renaming one breaks the links to it.
- `<span data-d="rts">` and similar are filled in with a date from `btr-cohorts.js`; leave them as they are.
- In the FAQ, each question is a `<details>` block: copy one to add a question.

## The shared parts

Everything outside the two markers is the same on every page and comes from `_build/build.py`.
After changing that file, run from the repo root:

```
python -I _build/build.py          # rewrites the shared parts of all 18 pages; each page's own part stays exactly as it is
python -I _build/check_links.py    # every internal link and #anchor exists
```

Run `check_links.py` also after renaming a page, a heading id or a link.

## A new cohort

1. Add a block to `btr-cohorts.js` (copy the last one; change the name, `home`, `timeline` and the dates).
2. Copy the cohort page and key-dates page of the same month (e.g. `september-cohort-2026.html` to
   `september-cohort-2027.html`) and change the cohort name in their own part.
3. In `_build/build.py`, add both pages to `PAGES` (copy the lines of the old ones, change name, title and `cohort`).
4. Run `build.py` and `check_links.py`.

## Other

- The project form (`submit-project.html`) sends to Formspree (`mreoryay`); the recipient is set in that Formspree account.
- Add `?today=2027-03-10` to any address to see the page as it would look on that day (banners, stages, "next" lists).
- `site.js`: shared behaviour (dates, cohort switch, due-soon banner, FAQ search). `assets/`: the MSP seal.
- `game.js`: the old "Thesis Runner" easter egg, not used by any page.
- `_build/history/`: the scripts that made these pages once from the previous design (Dec 2026), kept for
  reference. Do not run `generate.py`: it would overwrite the pages with the old text.
  GitHub Pages does not publish folders starting with `_`.
