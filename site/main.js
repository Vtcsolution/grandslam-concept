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

  // things rise in as they are reached
  var items = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    items.forEach(function (el, i) { el.style.setProperty("--d", (i % 3) * 70 + "ms"); io.observe(el); });
  } else items.forEach(function (el) { el.classList.add("is-in"); });

  // the hero pizza turns a little as the page moves
  var art = document.querySelector(".plate__art");
  if (art && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    var waiting = false;
    window.addEventListener("scroll", function () {
      if (waiting) return;
      waiting = true;
      requestAnimationFrame(function () { art.style.setProperty("--spin", Math.min(window.scrollY, 900) / 22 + "deg"); waiting = false; });
    }, { passive: true });
  }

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
