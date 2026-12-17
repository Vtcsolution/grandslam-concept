// Grand Slam Pizza concept. Plain script: the page works without it; the 3D is loaded later, on its own.
(function () {
  "use strict";
  var doc = document, root = doc.documentElement, $ = function (id) { return doc.getElementById(id); };
  var calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // phone number: set data-phone on <body> (digits with country code) and every Call button appears
  var phone = (doc.body.dataset.phone || "").replace(/[^\d+]/g, "");
  if (phone) doc.querySelectorAll("[data-call]").forEach(function (a) { a.href = "tel:" + phone; a.hidden = false; });

  // open now, worked out from the listed hours in the restaurant's own time (Los Angeles)
  (function () {
    var open = 11 * 60, close = { 0: 20, 1: 20, 2: 20, 3: 20, 4: 20, 5: 21, 6: 21 }, parts = {};
    try { new Intl.DateTimeFormat("en-US", { timeZone: "America/Los_Angeles", weekday: "short", hour: "numeric", minute: "numeric", hour12: false }).formatToParts(new Date()).forEach(function (p) { parts[p.type] = p.value; }); } catch (e) { return; }
    var day = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].indexOf(parts.weekday), now = (+parts.hour % 24) * 60 + +parts.minute;
    if (day < 0) return;
    var row = doc.querySelector('.hours tr[data-day="' + day + '"]'); if (row) row.classList.add("is-today");
    var isOpen = now >= open && now < close[day] * 60, pm = function (h) { return (h - 12) + ":00 pm"; };
    var text = isOpen ? "Open now until " + pm(close[day]) : now < open ? "Opens today at 11:00 am" : "Closed now. Opens tomorrow at 11:00 am";
    ["openText", "openBig"].forEach(function (id) { if ($(id)) $(id).textContent = text; });
    ["openDot", "openDot2"].forEach(function (id) { if ($(id)) $(id).classList.toggle("is-closed", !isOpen); });
  })();

  // phone menu
  var burger = $("burger"), nav = $("nav");
  if (burger) {
    var setNav = function (on) { nav.classList.toggle("is-open", on); burger.setAttribute("aria-expanded", String(on)); burger.setAttribute("aria-label", on ? "Close menu" : "Open menu"); burger.querySelector("use").setAttribute("href", on ? "#i-close" : "#i-menu"); };
    burger.addEventListener("click", function () { setNav(!nav.classList.contains("is-open")); });
    nav.addEventListener("click", function (e) { if (e.target.closest("a")) setNav(false); });
    doc.addEventListener("keydown", function (e) { if (e.key === "Escape" && nav.classList.contains("is-open")) { setNav(false); burger.focus(); } });
  }

  // things rise in as they are reached
  var items = doc.querySelectorAll(".reveal, .sec__head, .catch");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target, row = el.closest(".tickets, .cards");
        (row ? row.querySelectorAll(".reveal") : [el]).forEach(function (x) { x.classList.add("is-in"); io.unobserve(x); });
      });
    }, { rootMargin: "0px 0px -12% 0px" });
    var n = 0, last = null;
    items.forEach(function (el) { if (el.parentNode !== last) { n = 0; last = el.parentNode; } el.style.setProperty("--d", Math.min(n++, 5) * 70 + "ms"); io.observe(el); });
    var band = doc.querySelector(".ticker");
    if (band) new IntersectionObserver(function (e) { band.classList.toggle("is-on", e[0].isIntersecting); }).observe(band);
  } else items.forEach(function (el) { el.classList.add("is-in"); });

  // top line and header shadow
  var bar = $("progress"), head = doc.querySelector(".head"), waiting = false;
  function onScroll() { var y = window.scrollY, max = root.scrollHeight - window.innerHeight; bar.style.transform = "scaleX(" + (max > 0 ? Math.min(1, y / max) : 0) + ")"; head.classList.toggle("is-stuck", y > 40); waiting = false; }
  window.addEventListener("scroll", function () { if (!waiting) { waiting = true; requestAnimationFrame(onScroll); } }, { passive: true });
  requestAnimationFrame(onScroll);

  // rewards form: a concept, so nothing is sent. DerbyFlow takes over this form on the real site.
  var join = $("join");
  if (join) join.addEventListener("submit", function (e) {
    e.preventDefault(); var f = $("join-phone"), done = $("join-done"), ok = f.value.replace(/\D/g, "").length >= 10;
    f.setAttribute("aria-invalid", String(!ok)); done.hidden = false;
    done.textContent = ok ? "You are in the lineup. On the live site DerbyFlow would now text your code." : "Please enter a 10 digit mobile number.";
    done.classList.toggle("is-bad", !ok);
  });

  // build your pizza: works on its own; the 3D pie listens in when it is there
  var BASE = 17.99, EACH = 2, picked = ["pepperoni"], scene = null;
  var tops = doc.querySelectorAll(".top"), total = $("billTotal");
  function bill() {
    var k = picked.length; $("billTops").textContent = k + (k === 1 ? " topping" : " toppings"); $("billTopsPrice").textContent = "$" + (k * EACH).toFixed(2);
    total.textContent = "$" + (BASE + k * EACH).toFixed(2); total.classList.remove("bump"); void total.offsetWidth; total.classList.add("bump");
    if (scene) scene.build(picked);
  }
  tops.forEach(function (b) { b.addEventListener("click", function () {
    var k = b.dataset.top, on = b.getAttribute("aria-pressed") !== "true"; b.setAttribute("aria-pressed", String(on));
    picked = picked.filter(function (x) { return x !== k; }); if (on) picked.push(k); bill();
  }); });

  // story chips light up as their toppings land
  var chips = doc.querySelectorAll("#drops a");
  function onStep(step) { chips.forEach(function (a) { a.classList.toggle("is-on", +a.dataset.step <= step); }); }

  // the 3D pie: only for visitors picked in <head>, only after the page has loaded and gone quiet
  function fallback() { root.classList.remove("gl-on", "gl-build"); if (scene) { try { scene.stop(); } catch (e) {} } scene = null; }
  function start3d() {
    var host = $("gl"), bHost = $("glBuild"), stage = $("stage");
    performance.mark("gs-load");
    import("./js/scene.js?v=3").then(function (m) {
      if (!m.supported()) return;
      performance.mark("gs-init");
      return m.init({ host: host, stage: stage, onStep: onStep, onFail: fallback, onReady: function () { root.classList.add("gl-on"); performance.mark("gs-first-frame"); } });
    }).then(function (sc) {
      if (!sc) return; scene = sc; performance.mark("gs-init-done");
      scene.build(picked); window.__gs = scene;
      // one canvas: it moves to the builder while the builder is on screen, and back
      new IntersectionObserver(function (e) {
        if (!scene) return; var on = e[0].isIntersecting;
        root.classList.toggle("gl-build", on); scene.mount(on ? bHost : host, on ? "build" : "stage");
      }, { rootMargin: "-12% 0px -12% 0px" }).observe(bHost);
    }).catch(fallback);
  }
  if (root.classList.contains("want3d") && !calm) {
    var kick = function () { (window.requestIdleCallback || function (f) { setTimeout(f, 200); })(start3d, { timeout: 1500 }); };
    if (doc.readyState === "complete") kick(); else window.addEventListener("load", kick, { once: true });
  }
})();
