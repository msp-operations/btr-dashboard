/*
  btr-cohorts.js: every BTR date, per cohort. THE ONLY PLACE DATES ARE KEPT.
  The home page, the cohort pages, the key-dates pages, the side boxes and the
  supervisor pages all read from this file, so a date is changed here once.

  Each student date:
    id     fixed name the pages look for (rts, start, proposal, proposal-grades,
           midterm-grades, thesis, video, final-grades, graduation)
    date   YYYY-MM-DD (Europe/Amsterdam)
    kind   "due" = students submit, "grades" = grades published, "mark" = start / end
    title  what it is
    time   the time as shown to students
    text   what happens (shown on the key-dates page)
  grading: the supervisors' and internal advisors' grade-submission deadlines.

  BTR_DETAILS (at the bottom): where "View details" in the due-soon banner goes,
  per deadline id. The same for every cohort, so a new cohort needs nothing here.

  New cohort: copy a block, change the dates, add a cohort page (copy
  february-cohort-2027.html and change data-cohort) and a key-dates page.
  Source of the dates (Dec 2026): the timeline pages and the supervisor pages
  of msp-btr.nl as they were on 10 Dec 2026, and the Request to Start dates on
  before-you-start.html.
*/
window.BTR_COHORTS = {
  "sep-2026": {
    name: "September 2026",
    home: "september-cohort-2026.html",
    timeline: "timeline-september.html",
    start: "2026-08-31",
    end: "2027-01-31",
    dates: [
      { id: "start", date: "2026-08-31", kind: "mark", title: "BTR Start Date", time: "All Day",
        text: "Official start of the Bachelor Thesis Research period for the September 2026 cohort." },
      { id: "proposal", date: "2026-09-28", kind: "due", title: "Proposal Deadline", time: "13:00 (1:00 PM)",
        text: "Submit your research proposal via Collent. Maximum 2000 words excluding references." },
      { id: "proposal-grades", date: "2026-10-19", kind: "grades", title: "Proposal Grades Published", time: "All Day",
        text: "Students receive their proposal grades and feedback in Canvas." },
      { id: "midterm-grades", date: "2026-11-09", kind: "grades", title: "Midterm Grades Published", time: "All Day",
        text: "Students receive their midterm practical grades in Canvas." },
      { id: "thesis", date: "2026-12-07", kind: "due", title: "Final Thesis Deadline", time: "13:00 (1:00 PM)",
        text: "Submit your final written thesis via Collent. Word count: 8,000-15,000 words. Maximum 25MB." },
      { id: "video", date: "2026-12-11", kind: "due", title: "Video & Peer Review Deadline", time: "13:00 Video / 23:59 Peer Review",
        text: "Submit your BTR video (5-7 minutes) via WeTransfer link in Collent by 13:00. Complete peer review by 23:59." },
      { id: "final-grades", date: "2027-01-18", kind: "grades", title: "Final Grades Published", time: "All Day",
        text: "Students receive their complete BTR grades including thesis, final practical, and video." },
      { id: "graduation", date: "2027-01-31", kind: "mark", title: "Graduation Day", time: "TBA",
        text: "Official graduation date (not ceremony date) for the September 2026 BTR cohort. Congratulations!" }
    ],
    grading: [
      { date: "2026-10-16", title: "Proposal grade (Research Supervisor + Internal Advisor)" },
      { date: "2026-11-06", title: "Midterm practical grade (Research Supervisor)" },
      { date: "2027-01-15", title: "Final grades, thesis (RS + IA), final practical (RS) and video (IA)" }
    ]
  },

  "feb-2027": {
    name: "February 2027",
    home: "february-cohort-2027.html",
    timeline: "timeline-february.html",
    start: "2027-01-25",
    end: "2027-06-30",
    dates: [
      { id: "rts", date: "2026-12-11", kind: "due", title: "Request to Start Deadline", time: "",
        text: "Submit your Request to Start in Collent (see Before you start, step 4)." },
      { id: "start", date: "2027-01-25", kind: "mark", title: "BTR Start Date", time: "All Day",
        text: "Official start of the Bachelor Thesis Research period for the February 2027 cohort." },
      { id: "proposal", date: "2027-03-01", kind: "due", title: "Proposal Deadline", time: "13:00 (1:00 PM)",
        text: "Submit your research proposal via Collent. Maximum 2000 words excluding references." },
      { id: "proposal-grades", date: "2027-03-22", kind: "grades", title: "Proposal Grades Published", time: "All Day",
        text: "Students receive their proposal grades and feedback in Canvas." },
      { id: "midterm-grades", date: "2027-04-12", kind: "grades", title: "Midterm Grades Published", time: "All Day",
        text: "Students receive their midterm practical grades in Canvas." },
      { id: "thesis", date: "2027-05-18", kind: "due", title: "Final Thesis Deadline", time: "13:00 (1:00 PM)",
        text: "Submit your final written thesis via Collent. Word count: 8,000-15,000 words. Maximum 25MB." },
      { id: "video", date: "2027-05-21", kind: "due", title: "Video & Peer-Review Deadline", time: "13:00 (Video) / 23:59 (Peer-Review)",
        text: "Submit your BTR video (5-7 minutes) via WeTransfer link in Collent by 13:00. Upload backup to SURFdrive. Video peer-review deadline is 23:59 the same day." },
      { id: "final-grades", date: "2027-06-07", kind: "grades", title: "Final Grades Published", time: "All Day",
        text: "Students receive their complete BTR grades including thesis, final practical, and video." },
      { id: "graduation", date: "2027-06-30", kind: "mark", title: "Graduation Day", time: "TBA",
        text: "Official graduation date (not ceremony date) for the February 2027 BTR cohort. Congratulations!" }
    ],
    grading: [
      { date: "2027-03-19", title: "Proposal grade (Research Supervisor + Internal Advisor)" },
      { date: "2027-04-09", title: "Midterm practical grade (Research Supervisor)" },
      { date: "2027-06-04", title: "Final grades, thesis (RS + IA), final practical (RS) and video (IA)" }
    ]
  },

  "sep-2027": {
    name: "September 2027",
    upcoming: true,
    dates: [
      { id: "rts", date: "2027-07-16", kind: "due", title: "Request to Start Deadline", time: "",
        text: "Submit your Request to Start in Collent (see Before you start, step 4)." }
    ],
    grading: []
  }
};

// "View details" in the due-soon banner: the page section that explains how to submit.
window.BTR_DETAILS = {
  rts: "before-you-start.html#request-to-start",
  proposal: "writing-the-proposal.html#submission",
  thesis: "writing-the-thesis.html#submission",
  video: "btr-video.html#submission"
};
