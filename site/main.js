// Grand Slam Pizza concept. Small, no library. Everything here is an extra: the page works without it.
(function () {
  var doc = document.documentElement;
  doc.classList.add("js");
  var $ = function (id) { return document.getElementById(id); };

  // phone menu
  var burger = $("burger"), nav = $("nav");
  function setNav(open) {
    nav.classList.toggle("is-open", open);
    burger.setAttribute("aria-expanded", String(open));
    burger.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    burger.querySelector("use").setAttribute("href", open ? "#i-close" : "#i-menu");
  }
  burger.addEventListener("click", function () { setNav(!nav.classList.contains("is-open")); });
  nav.addEventListener("click", function (e) { if (e.target.closest("a")) setNav(false); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && nav.classList.contains("is-open")) { setNav(false); burger.focus(); } });

  // open now? Worked out in the restaurant's own time (Pacific), from the hours table on the page.
  try {
    var parts = new Intl.DateTimeFormat("en-US", { timeZone: "America/Los_Angeles", weekday: "short", hour: "numeric", minute: "numeric", hour12: false }).formatToParts(new Date());
    var get = function (t) { return parts.find(function (p) { return p.type === t; }).value; };
    var day = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].indexOf(get("weekday"));
    var now = (Number(get("hour")) % 24) * 60 + Number(get("minute"));
    var row = document.querySelector('.hours tr[data-day="' + day + '"]');
    if (row) {
      row.classList.add("is-today");
      var said = row.querySelector("td").textContent;
      var m = said.match(/(\d+):(\d+)\s*(am|pm)\s*to\s*(\d+):(\d+)\s*(am|pm)/i);
      if (m) {
        var mins = function (h, mm, ap) { return ((Number(h) % 12) + (ap.toLowerCase() === "pm" ? 12 : 0)) * 60 + Number(mm); };
        var open = now >= mins(m[1], m[2], m[3]) && now < mins(m[4], m[5], m[6]);
        $("openText").textContent = open ? "Open now until " + m[4] + ":" + m[5] + " " + m[6] : "Closed now. Today " + said;
        $("openDot").classList.toggle("is-closed", !open);
      }
    }
  } catch (e) { /* the plain hours stay as written */ }

  var calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // numbers count up once, when they are first seen
  function countUp(el) {
    var to = Number(el.dataset.count), t0 = null;
    if (calm || !to) return;
    el.textContent = "0";
    requestAnimationFrame(function step(t) {
      if (!t0) t0 = t;
      var x = Math.min(1, (t - t0) / 1100);
      el.textContent = Math.round(to * (1 - Math.pow(1 - x, 3)));
      if (x < 1) requestAnimationFrame(step);
    });
  }

  // things rise in as they are reached; each card gets its own small turn and delay
  var items = document.querySelectorAll(".reveal, .sec__head");
  document.querySelectorAll(".dish__art").forEach(function (el, i) { el.style.setProperty("--turn", [-18, 22, 8, -30, 16, 0][i % 6] + "deg"); });
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target;
        el.classList.add("is-in");
        if (el.classList.contains("ticket")) document.querySelectorAll(".ticket").forEach(function (t) { t.classList.add("is-in"); io.unobserve(t); });   // the ones off to the side of a phone row too
        el.querySelectorAll("[data-count]").forEach(countUp);
        if (el.classList.contains("scorecard") && !calm) {   // the scorecard fills in, one inning after another
          el.querySelectorAll("[data-hit]").forEach(function (li, n) { li.classList.remove("on"); setTimeout(function () { li.classList.add("on"); }, 350 + n * 280); });
        }
        io.unobserve(el);
      });
    }, { rootMargin: "0px 0px -10% 0px" });
    var n = 0, last = null;
    items.forEach(function (el) {
      if (el.parentNode !== last) { n = 0; last = el.parentNode; }
      el.style.setProperty("--d", Math.min(n++, 5) * 80 + "ms");
      io.observe(el);
    });
  } else items.forEach(function (el) { el.classList.add("is-in"); });
  document.querySelectorAll(".hero [data-count]").forEach(function (el) { setTimeout(function () { countUp(el); }, 700); });

  // the running band only runs while it is on screen
  var band = document.querySelector(".ticker");
  if (band && "IntersectionObserver" in window) new IntersectionObserver(function (e) { band.classList.toggle("is-on", e[0].isIntersecting); }).observe(band);
  else if (band) band.classList.add("is-on");

  // on scroll: the bar on top grows, the header lifts, the pizza turns and its slice comes out, the big word drifts
  var art = document.querySelector(".plate__art"), slice = document.querySelector(".plate__slice"), ghost = document.querySelector(".ghost");
  var bar = $("progress"), head = document.querySelector(".head"), waiting = false;
  function onScroll() {
    var y = window.scrollY, max = document.documentElement.scrollHeight - window.innerHeight;
    bar.style.transform = "scaleX(" + (max > 0 ? Math.min(1, y / max) : 0) + ")";
    head.classList.toggle("is-stuck", y > 40);
    if (!calm && y < 1200) {
      if (art) art.style.setProperty("--spin", y / 16 + "deg");
      if (slice) slice.style.setProperty("--pull", Math.min(30, 10 + y / 12) + "px");
      if (ghost) ghost.style.setProperty("--drift", y * 0.18 + "px");
    }
    waiting = false;
  }
  window.addEventListener("scroll", function () { if (!waiting) { waiting = true; requestAnimationFrame(onScroll); } }, { passive: true });
  if (slice && !calm) setTimeout(function () { slice.style.setProperty("--pull", "10px"); }, 1300);
  onScroll();

  // rewards form: checks the number, then hands over to DerbyFlow when that is connected
  var join = $("join");
  join.addEventListener("submit", function (e) {
    e.preventDefault();
    var input = $("join-phone"), done = $("join-done"), digits = input.value.replace(/\D/g, "");
    var ok = digits.length === 10 || (digits.length === 11 && digits[0] === "1");
    input.setAttribute("aria-invalid", String(!ok));
    done.hidden = false;
    done.classList.toggle("is-bad", !ok);
    done.textContent = ok ? "You are in. In the live site DerbyFlow texts your code and adds your free medium pizza." : "Please enter a 10-digit mobile number.";
    if (!ok) input.focus();
  });

  // catering: how much food for how many people (a rule of thumb, 3 slices each)
  var out = $("sizerOut");
  document.querySelectorAll(".chip").forEach(function (chip) {
    chip.addEventListener("click", function () {
      document.querySelectorAll(".chip").forEach(function (c) { c.classList.remove("is-on"); c.setAttribute("aria-pressed", "false"); });
      chip.classList.add("is-on"); chip.setAttribute("aria-pressed", "true");
      var n = Number(chip.dataset.n), pies = Math.ceil((n * 3) / 8), wings = Math.max(2, Math.round(n / 5)), salads = Math.max(1, Math.round(n / 12));
      out.innerHTML = "<b>" + pies + " large pizzas</b>, " + wings + " lb of wings and " + salads + " large salad" + (salads > 1 ? "s" : "") + " feed about " + n + ".";
    });
  });
})();
