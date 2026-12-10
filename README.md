# msp-btr.nl

The website of the Bachelor Thesis Research (BTR) of the Maastricht Science Programme.
GitHub Pages serves the `main` branch at msp-btr.nl (see `CNAME`).

## Everyday changes

| What | Where |
|---|---|
| A date (deadline, grades, graduation, supervisor grading deadline) | `btr-cohorts.js`, nothing else. Every page reads its dates from there. |
| A new project in the catalogue | `projects-data.js` (instructions at the top of that file). |
| Text on a page | `_build/content/<page>.html`, then run the build (below). |
| Header, tabs, side boxes, footer | `_build/build.py`, then run the build. |
| Look (colours, spacing, fonts) | `site.css`. No build needed. |

The project form (`submit-project.html`) sends to Formspree (`mreoryay`); the recipient is set in that Formspree account.

## Build

```
python -I _build/build.py          # writes all 18 .html pages in the repo root
python -I _build/check_links.py    # every internal link and #anchor exists
python -I _build/check_built.py    # no text from _build/content is missing in the built pages
```

The built pages are committed, so the site itself needs no build step. Do not edit the built
`.html` files by hand: the next build overwrites them.

## A new cohort

1. Add a block to `btr-cohorts.js` (copy the last one, change the name, `home`, `timeline` and dates).
2. In `_build/build.py`: add the cohort page and key-dates page to `PAGES` and to the `__main__` list
   (`course_home(...)` and `keydates(...)`), and the name to `cohort_name()`.
3. Run the build.

## Files

- `site.css`, `site.js`: the one stylesheet and the shared script (dates, cohort switch, due-soon banner, FAQ search).
- `btr-cohorts.js`: all dates. `projects-data.js`: the project catalogue.
- `assets/`: the MSP seal.
- `_build/`: content, build and checks (GitHub Pages does not publish folders starting with `_`).
  `convert.py` made the content files once from the previous design (Dec 2026); it is kept for reference.
- `game.js`: the old "Thesis Runner" easter egg, not used by any page.

Add `?today=2027-03-10` to any address to see the page as it would look on that day.
