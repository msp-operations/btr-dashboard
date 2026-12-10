/*
  site.js: the small amount of behaviour every page shares.
  - fills in dates from btr-cohorts.js (elements with data-d / data-dates / data-grading / #keydates)
  - remembers the visitor's cohort (top-bar switch) and marks the current stage on the home page
  - shows the "due soon" banner (anything due in the next 7 days)
  - filters the FAQ (search box, also from ?q= in the address)
  Add ?today=2027-03-10 to any address to see a page as it looks on another day.
*/
(function () {
  "use strict";
  var C = window.BTR_COHORTS || {};
  var KEY = "btr-cohort";

  // ---------- dates ----------
  function parse(s) { return new Date(s + "T00:00:00"); }
  function today() {
    var q = new URLSearchParams(location.search).get("today");
    var d = q ? parse(q) : new Date();
    d.setHours(0, 0, 0, 0);
    return d;
  }
  var T = today();
  function days(s) { return Math.round((parse(s) - T) / 86400000); }
  function fmt(s, f) {
    var d = parse(s);
    if (f === "short") return d.toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" });
    if (f === "day") return d.toLocaleDateString("en-GB", { day: "numeric" });
    if (f === "month") return d.toLocaleDateString("en-GB", { month: "short" });
    if (f === "dmy") return d.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
    if (f === "dm") return d.toLocaleDateString("en-GB", { day: "numeric", month: "long" });
    return d.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
  }
  function when(n) {
    if (n === 0) return "today";
    if (n === 1) return "tomorrow";
    if (n === -1) return "yesterday";
    if (n < 0) return "passed";
    if (n < 14) return "in " + n + " days";
    if (n < 63) return "in " + Math.round(n / 7) + " weeks";
    return "in " + Math.round(n / 30.4) + " months";
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function find(cohort, id) {
    var list = (C[cohort] || {}).dates || [];
    for (var i = 0; i < list.length; i++) if (list[i].id === id) return list[i];
    return null;
  }

  // ---------- which cohort ----------
  function running() {
    var best = null;
    Object.keys(C).forEach(function (k) {
      var c = C[k];
      if (!c.start) return;
      if (parse(c.start) <= T && parse(c.end) >= T && !best) best = k;
    });
    if (best) return best;
    // between cohorts: the next one to start
    var next = Object.keys(C).filter(function (k) { return C[k].start && parse(C[k].start) > T; })
      .sort(function (a, b) { return parse(C[a].start) - parse(C[b].start); })[0];
    return next || Object.keys(C)[0];
  }
  var fixed = document.body.getAttribute("data-cohort");
  var stored = null;
  try { stored = localStorage.getItem(KEY); } catch (e) { /* private mode */ }
  var cohort = (fixed && C[fixed]) ? fixed : (stored && C[stored] && C[stored].home ? stored : running());

  // ---------- top-bar cohort switch ----------
  var sw = document.getElementById("cohort-switch");
  if (sw) {
    Object.keys(C).forEach(function (k) {
      if (!C[k].home) return;
      var o = document.createElement("option");
      o.value = k; o.textContent = C[k].name;
      if (k === cohort) o.selected = true;
      sw.appendChild(o);
    });
    sw.addEventListener("change", function () {
      try { localStorage.setItem(KEY, sw.value); } catch (e) { /* ignore */ }
      var page = document.body.getAttribute("data-page");
      if (fixed && page === "home") location.href = C[sw.value].home;
      else if (fixed && page === "keydates") location.href = C[sw.value].timeline;
      else location.reload();
    });
  }
  document.querySelectorAll("[data-cohort-name]").forEach(function (el) { el.textContent = C[cohort].name; });
  document.querySelectorAll("a[data-keydates]").forEach(function (a) { a.href = C[cohort].timeline; });
  document.querySelectorAll("a[data-cohort-home]").forEach(function (a) { a.href = C[cohort].home; });

  // ---------- single dates: <span data-d="proposal" data-f="long|short|dm|time|when"> ----------
  document.querySelectorAll("[data-d]").forEach(function (el) {
    var c = el.getAttribute("data-c") || cohort;
    var d = find(c, el.getAttribute("data-d"));
    if (!d) { el.closest("[data-optional]") ? el.closest("[data-optional]").hidden = true : (el.textContent = "to be announced"); return; }
    var f = el.getAttribute("data-f") || "long";
    if (f === "time") el.textContent = d.time && d.time !== "All Day" && d.time !== "TBA" ? d.time : "";
    else if (f === "when") el.textContent = when(days(d.date));
    else el.textContent = fmt(d.date, f);
    var row = el.closest("[data-when]");
    if (row) row.setAttribute("data-when", days(d.date) < 0 ? "past" : days(d.date) <= 7 ? "soon" : "later");
  });

  // ---------- home: current stage ----------
  var stages = Array.prototype.slice.call(document.querySelectorAll("[data-stage-end]"));
  if (stages.length) {
    var now = -1;
    stages.forEach(function (st, i) {
      var d = find(cohort, st.getAttribute("data-stage-end"));
      if (now < 0 && d && parse(d.date) >= T) now = i;
    });
    if (now < 0) now = stages.length - 1;
    stages.forEach(function (st, i) {
      st.classList.toggle("is-done", i < now);
      st.classList.toggle("is-now", i === now);
      var link = document.querySelector('.stage-nav a[href="#' + st.id + '"]');
      if (link) { link.classList.toggle("is-done", i < now); link.classList.toggle("is-now", i === now); }
      // finished stages fold up (click the heading to open them again)
      var head = st.querySelector(".stage-head");
      if (i < now && head) {
        head.setAttribute("role", "button"); head.setAttribute("tabindex", "0"); head.setAttribute("aria-expanded", "false");
        var flip = function () { var o = st.classList.toggle("is-open"); head.setAttribute("aria-expanded", o ? "true" : "false"); };
        head.addEventListener("click", flip);
        head.addEventListener("keydown", function (ev) { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); flip(); } });
      }
    });
    if (location.hash.indexOf("#stage-") === 0) { var s0 = document.querySelector(location.hash); if (s0) s0.classList.add("is-open"); }
    document.querySelectorAll('.stage-nav a').forEach(function (a) { a.addEventListener("click", function () { var s1 = document.querySelector(a.getAttribute("href")); if (s1) s1.classList.add("is-open"); }); });
  }

  // ---------- "next dates" list: <ol data-next="4"> ----------
  document.querySelectorAll("[data-next]").forEach(function (ol) {
    var n = +ol.getAttribute("data-next") || 3;
    var list = (C[cohort].dates || []).filter(function (d) { return days(d.date) >= 0; }).slice(0, n);
    if (!list.length) { ol.outerHTML = '<p class="muted">All dates of this cohort have passed.</p>'; return; }
    ol.innerHTML = list.map(function (d) {
      var t = d.time && d.time !== "All Day" && d.time !== "TBA" ? " · " + esc(d.time) : "";
      return '<li class="' + (days(d.date) <= 7 ? "soon" : "") + '"><span class="dt">' + esc(fmt(d.date, "short")) +
        '</span><span class="what">' + esc(d.title) + '<small>' + esc(when(days(d.date))) + t + "</small></span></li>";
    }).join("");
  });

  // ---------- side box: this stage's dates, <ul data-dates="proposal,proposal-grades"> ----------
  document.querySelectorAll("[data-dates]").forEach(function (ul) {
    var ids = ul.getAttribute("data-dates").split(",");
    var html = ids.map(function (id) {
      var d = find(cohort, id.trim());
      if (!d) return "";
      var t = d.time && d.time !== "All Day" && d.time !== "TBA" ? ", " + esc(d.time) : "";
      return '<li class="' + (days(d.date) < 0 ? "past" : "") + '"><strong>' + esc(d.title) + "</strong>" +
        esc(fmt(d.date, "long")) + t + "</li>";
    }).join("");
    ul.innerHTML = html || "<li>No dates set for this cohort yet.</li>";
  });

  // ---------- Request to Start deadlines of every cohort still to come: <ul data-rts> ----------
  document.querySelectorAll("[data-rts]").forEach(function (ul) {
    var rows = [];
    Object.keys(C).forEach(function (k) {
      var d = find(k, "rts");
      if (d && days(d.date) >= 0) rows.push('<li><strong>' + esc(C[k].name) + " cohort</strong>" + esc(fmt(d.date, "long")) + " (" + esc(when(days(d.date))) + ")</li>");
    });
    if (rows.length) ul.innerHTML = rows.join("");
  });

  // ---------- key-dates table ----------
  var kd = document.getElementById("keydates");
  if (kd) {
    var marked = false;
    kd.querySelector("tbody").innerHTML = (C[cohort].dates || []).map(function (d) {
      var n = days(d.date), cls = n < 0 ? "past" : "";
      var tag = "";
      if (n < 0) tag = '<span class="tag done">Passed</span>';
      else if (!marked) { marked = true; cls = "next"; tag = '<span class="tag next">Next</span>'; }
      var kind = d.kind === "due" ? "Submit" : d.kind === "grades" ? "Grades" : "Milestone";
      return '<tr class="' + cls + '" id="d-' + d.id + '"><td class="date"><strong>' + esc(fmt(d.date, "long")) + "</strong><small>" +
        esc(d.time && d.time !== "All Day" ? d.time : "All day") + "</small></td><td><span class=\"kind kind-" + d.kind + "\">" + kind +
        "</span></td><td><strong>" + esc(d.title) + "</strong> " + tag + "<p>" + esc(d.text) + "</p></td></tr>";
    }).join("");
  }

  // ---------- supervisors: grading deadlines, <div data-grading> ----------
  document.querySelectorAll("[data-grading]").forEach(function (box) {
    box.innerHTML = Object.keys(C).filter(function (k) { return (C[k].grading || []).length; }).map(function (k) {
      return "<h4>" + esc(C[k].name) + " cohort</h4><ul class=\"datelist\">" + C[k].grading.map(function (g) {
        return '<li class="' + (days(g.date) < 0 ? "past" : "") + '"><strong>' + esc(fmt(g.date, "long")) + "</strong>" + esc(g.title) + "</li>";
      }).join("") + "</ul>";
    }).join("");
  });

  // ---------- due-soon banner ----------
  var banner = document.getElementById("due-banner");
  if (banner) {
    var DETAILS = window.BTR_DETAILS || {}; // "View details" per deadline, set in btr-cohorts.js
    var lines = [];
    Object.keys(C).forEach(function (k) {
      (C[k].dates || []).forEach(function (d) {
        var n = days(d.date);
        if (d.kind !== "due" || n < 0 || n > 7) return;
        if (k !== cohort && d.id !== "rts") return; // other cohorts: only their Request to Start
        var links = [];
        if (DETAILS[d.id]) links.push('<a href="' + esc(DETAILS[d.id]) + '">View details</a>');
        if (C[k].timeline) links.push('<a href="' + esc(C[k].timeline) + '">All dates</a>');
        if (!links.length) links.push('<a href="before-you-start.html#request-to-start">All dates</a>');
        lines.push('<p><strong>' + esc(C[k].name) + ": " + esc(d.title) + "</strong> " + esc(when(n)) + ", " + esc(fmt(d.date, "long")) +
          (d.time ? ", " + esc(d.time) : "") + ". " + links.join(" · ") + "</p>");
      });
    });
    if (lines.length) { banner.querySelector(".wrap").innerHTML = lines.join(""); banner.hidden = false; }
  }

  // ---------- open a <details> when the address points into it ----------
  function openTarget() {
    if (!location.hash) return;
    var el = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (!el) return;
    var d = el.tagName === "DETAILS" ? el : el.closest("details");
    if (d) { d.open = true; el.scrollIntoView(); }
  }
  window.addEventListener("hashchange", openTarget);
  openTarget();

  // ---------- FAQ search ----------
  var q = document.getElementById("faq-q");
  if (q) {
    var qs = Array.prototype.slice.call(document.querySelectorAll("section.faqcat details"));
    var cats = Array.prototype.slice.call(document.querySelectorAll("section.faqcat"));
    var count = document.getElementById("faq-count");
    var run = function () {
      var words = q.value.toLowerCase().split(/\s+/).filter(Boolean);
      var shown = 0;
      qs.forEach(function (d) {
        var hay = d.textContent.toLowerCase();
        var hit = words.every(function (w) { return hay.indexOf(w) >= 0; });
        d.hidden = !hit;
        if (words.length) d.open = hit && words.length > 0 && shown < 3 ? true : d.open && hit;
        if (hit) shown++;
      });
      cats.forEach(function (c) { c.hidden = !c.querySelector("details:not([hidden])"); });
      if (count) count.textContent = words.length ? shown + (shown === 1 ? " question matches" : " questions match") + " “" + q.value + "”" : "";
    };
    q.addEventListener("input", run);
    var start = new URLSearchParams(location.search).get("q");
    if (start) { q.value = start; run(); }
  }
})();
