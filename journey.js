/*
  journey.js: the step-by-step "Before you start" page.
  - shows one step at a time (step bar on top, Back / Next under each step); the browser's
    Back button goes to the previous step
  - step 1 and step 3 ask a question; only the chosen path is shown, Next waits for an answer
  - answers are remembered in this browser only (localStorage); "Start again" clears them
  - reminders where an answer matters later (145-149 ECTS + external BTR; step 4 per answer)
  - old links keep working: #eligibility, #elig-145-149, #location, #loc-external,
    #request-to-start, #what-next ... open the right step (and path, without saving it)
  - find-in-page (Ctrl+F) still finds text in the other steps and opens that step
  Without JavaScript the page simply shows every step and every path.
*/
(function () {
  "use strict";
  var J = document.getElementById("journey");
  if (!J) return;
  var KEY = "btr-journey";
  var steps = Array.prototype.slice.call(J.querySelectorAll("section.step"));
  var tabs = Array.prototype.slice.call(J.querySelectorAll(".stepper a"));
  var state = {};
  try { state = JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) { state = {}; }
  var saved = { ects: state.ects, place: state.place }; // answers the student gave (not ones opened by a link)
  function save() { try { localStorage.setItem(KEY, JSON.stringify({ ects: saved.ects, place: saved.place, step: state.step })); } catch (e) { /* private mode */ } }

  document.documentElement.classList.add("js-journey");

  // ---------- answers ----------
  var labels = {};
  var pointer = false; // true while a mouse/touch click is changing an answer
  J.addEventListener("pointerdown", function () { pointer = true; setTimeout(function () { pointer = false; }, 600); });
  J.querySelectorAll("fieldset.choices").forEach(function (fs) {
    var name = fs.getAttribute("data-choice");
    fs.querySelectorAll("input").forEach(function (inp) {
      labels[name + "=" + inp.value] = inp.parentNode.querySelector("b").textContent;
      inp.addEventListener("change", function () { choose(name, inp.value, true, pointer); });
    });
  });

  function choose(name, value, keep, scroll) {
    state[name] = value;
    if (keep) { saved[name] = value; save(); }
    var fs = J.querySelector('fieldset[data-choice="' + name + '"]');
    var input = fs.querySelector('input[value="' + value + '"]');
    if (input) input.checked = true;
    fs.querySelectorAll("label.choice").forEach(function (l) { l.classList.toggle("is-chosen", l.contains(input)); });
    var step = fs.closest("section.step");
    step.querySelectorAll(".path").forEach(function (p) { p.classList.toggle("is-chosen", p.getAttribute("data-path") === value); });
    updateNav(step);
    summary();
    reminders();
    if (scroll) {
      var chosen = step.querySelector(".path.is-chosen");
      if (chosen && chosen.getBoundingClientRect().top > window.innerHeight * 0.7) chosen.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  // ---------- Back / Next under each step ----------
  steps.forEach(function (st, i) {
    var nav = document.createElement("div");
    nav.className = "stepnav";
    var html = "";
    if (i > 0) html += '<button type="button" class="btn ghost" data-go="' + (i - 1) + '">Back</button>';
    if (i < steps.length - 1) html += '<button type="button" class="btn" data-go="' + (i + 1) + '">Next: ' + steps[i + 1].getAttribute("data-label") + "</button>";
    else html += '<a class="btn" href="index.html">Go to the BTR home page</a>';
    html += '<p class="stepnav-hint" hidden>Choose one of the options above to continue.</p>';
    nav.innerHTML = html;
    st.appendChild(nav);
    nav.querySelectorAll("[data-go]").forEach(function (b) {
      b.addEventListener("click", function () { show(+b.getAttribute("data-go"), true); });
    });
    // Ctrl+F finds text in a hidden step: open that step
    st.addEventListener("beforematch", function () { show(i, false); });
  });

  function answered(st) {
    var fs = st.querySelector("fieldset.choices");
    return !fs || !!state[fs.getAttribute("data-choice")];
  }
  function updateNav(st) {
    var next = st.querySelector('.stepnav .btn[data-go="' + (steps.indexOf(st) + 1) + '"]');
    var ok = answered(st);
    if (next) { next.disabled = !ok; next.setAttribute("aria-disabled", ok ? "false" : "true"); }
    var hint = st.querySelector(".stepnav-hint");
    if (hint) hint.hidden = ok || !next;
  }

  // ---------- show one step ----------
  var current = 0;
  function show(i, move, target) {
    current = Math.max(0, Math.min(steps.length - 1, i));
    steps.forEach(function (st, k) {
      if (k === current) st.removeAttribute("hidden");
      else st.setAttribute("hidden", "until-found");
      st.classList.toggle("is-current", k === current);
    });
    tabs.forEach(function (a, k) {
      a.parentNode.classList.toggle("is-current", k === current);
      a.parentNode.classList.toggle("is-done", k < current);
      if (k === current) a.setAttribute("aria-current", "step"); else a.removeAttribute("aria-current");
    });
    state.step = current;
    save();
    summary();
    if (move) {
      // a new history entry per step, so the browser's Back button goes to the previous step
      if (history.pushState && location.hash !== "#" + steps[current].id) history.pushState(null, "", "#" + steps[current].id);
      J.scrollIntoView({ behavior: "smooth", block: "start" });
      var h = steps[current].querySelector("h2");
      if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
    } else if (target) {
      target.scrollIntoView({ block: "start" });
    }
  }
  tabs.forEach(function (a, k) {
    a.addEventListener("click", function (ev) { ev.preventDefault(); show(k, true); });
  });

  // ---------- "Your path" box and the answers line above the steps ----------
  var box = document.querySelector("[data-journey-summary]");
  var status = document.createElement("p");
  status.className = "journey-status";
  J.insertBefore(status, J.firstChild);
  function answersText() {
    var a = [];
    if (state.ects) a.push(labels["ects=" + state.ects]);
    if (state.place) a.push(labels["place=" + state.place]);
    return a.join(" · ");
  }
  function reset() {
    state = {}; saved = {}; save();
    J.querySelectorAll("fieldset.choices input").forEach(function (inp) { inp.checked = false; });
    J.querySelectorAll(".is-chosen").forEach(function (el) { el.classList.remove("is-chosen"); });
    steps.forEach(updateNav);
    reminders();
    show(0, true);
  }
  function summary() {
    var ans = answersText();
    status.innerHTML = ans ? "Your answers: <strong>" + ans + '</strong> <button type="button" class="linkbtn">Start again</button>' : "";
    status.hidden = !ans;
    var b0 = status.querySelector("button");
    if (b0) b0.addEventListener("click", reset);
    if (!box) return;
    var notes = { 0: state.ects ? labels["ects=" + state.ects] : "", 2: state.place ? labels["place=" + state.place] : "" };
    var html = steps.map(function (st, k) {
      var cls = k === current ? "is-current" : (k < current ? "is-done" : "");
      var note = notes[k] ? "<small>" + notes[k] + "</small>" : "";
      return '<li class="' + cls + '"><a href="#' + st.id + '" data-k="' + k + '">' + st.getAttribute("data-label") + "</a>" + note + "</li>";
    }).join("");
    box.innerHTML = '<h3>Your path</h3><ol class="pathlist">' + html + "</ol>" +
      (ans ? '<p class="muted" style="margin:10px 0 0;font-size:14px"><button type="button" class="linkbtn" data-reset>Start again</button></p>' : "");
    box.querySelectorAll("a[data-k]").forEach(function (a) {
      a.addEventListener("click", function (ev) { ev.preventDefault(); show(+a.getAttribute("data-k"), true); });
    });
    var r = box.querySelector("[data-reset]");
    if (r) r.addEventListener("click", reset);
  }

  // ---------- reminders that follow from earlier answers (the page's own words) ----------
  function note(where, html) {
    var d = document.createElement("div");
    d.className = "note rule";
    d.hidden = true;
    d.innerHTML = html;
    where.parentNode.insertBefore(d, where.nextSibling);
    return d;
  }
  var loc = document.getElementById("location");
  var rts = document.getElementById("request-to-start");
  var rLoc = note(loc.querySelector("fieldset.choices"),
    "<p><strong>You chose 145-149 ECTS:</strong> with an additional module, the BTR must be in Maastricht (see the Additional Module Requirements in step 1).</p>");
  var r145 = note(rts.querySelector("h2"),
    "<p><strong>You chose 145-149 ECTS:</strong> Indicate you're doing an additional module on your RTS form.</p>");
  var rBelow = note(rts.querySelector("h2"),
    "<p><strong>You chose below 145 ECTS:</strong> if courses or a project are still under grading, submit your Request to Start as normal; approval is confirmed when the grades land. " +
    "With nothing under grading, you need special permission first: email the BTR Office (see step 1).</p>");
  function reminders() {
    rLoc.hidden = !(state.ects === "145-149" && state.place === "external");
    r145.hidden = state.ects !== "145-149";
    rBelow.hidden = state.ects !== "below145";
  }

  // ---------- Copy buttons in the external agreement guide ----------
  document.querySelectorAll(".formguide li[data-copy]").forEach(function (li) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = "copy";
    b.textContent = "Copy";
    b.setAttribute("aria-label", "Copy " + li.querySelector(".field").textContent.replace(":", ""));
    b.addEventListener("click", function () {
      var text = li.getAttribute("data-copy");
      var done = function () { b.textContent = "Copied"; setTimeout(function () { b.textContent = "Copy"; }, 1600); };
      if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, function () {});
      else { var t = document.createElement("textarea"); t.value = text; document.body.appendChild(t); t.select(); try { document.execCommand("copy"); done(); } catch (e) { /* ignore */ } t.remove(); }
    });
    li.appendChild(b);
  });

  // ---------- start: from the address, else from what was saved ----------
  if (state.ects) choose("ects", state.ects, false, false);
  if (state.place) choose("place", state.place, false, false);
  steps.forEach(updateNav);

  function fromHash() {
    var id = decodeURIComponent(location.hash.slice(1));
    var el = id && document.getElementById(id);
    if (!el || !J.contains(el)) return false;
    var path = el.classList.contains("path") ? el : el.closest(".path");
    if (path) {
      // a link to one path shows that path, but does not overwrite the student's saved answer
      var fs = path.closest("section.step").querySelector("fieldset.choices");
      if (fs) choose(fs.getAttribute("data-choice"), path.getAttribute("data-path"), false, false);
    }
    var st = el.closest("section.step");
    if (!st) return false;
    show(steps.indexOf(st), false, st === el ? J : el);
    return true;
  }
  window.addEventListener("popstate", fromHash);
  window.addEventListener("hashchange", fromHash);
  if (!fromHash()) show(typeof state.step === "number" ? state.step : 0, false);
})();
