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

  // club and catering forms: same idea, nothing is sent
  doc.querySelectorAll("form[data-demo]").forEach(function (f) { f.addEventListener("submit", function (e) {
    e.preventDefault(); var ph = f.querySelector('input[type="tel"]'), done = f.querySelector(".join__done"), ok = ph.value.replace(/\D/g, "").length >= 10;
    ph.setAttribute("aria-invalid", String(!ok)); done.hidden = false; done.textContent = ok ? f.dataset.done : "Please enter a 10 digit mobile number."; done.classList.toggle("is-bad", !ok);
  }); });

  // ---------- menu data, money ----------
  var DATA = {}; try { DATA = JSON.parse($("menuData").textContent); } catch (e) {}
  var money = function (n) { return "$" + n.toFixed(2); }, scene = null;

  // ---------- cart: kept on this device only; nothing is sent and nothing is charged ----------
  var cart = []; try { cart = JSON.parse(localStorage.getItem("gs-cart") || "[]") || []; } catch (e) {}
  var dlg = $("cart"), list = $("cartList"), toastEl = $("toast"), toastT = 0;
  function el(tag, cls, text) { var x = doc.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; }
  function icon(n) { var sv = doc.createElementNS("http://www.w3.org/2000/svg", "svg"), u = doc.createElementNS("http://www.w3.org/2000/svg", "use"); sv.setAttribute("class", "i"); sv.setAttribute("aria-hidden", "true"); u.setAttribute("href", "#i-" + n); sv.appendChild(u); return sv; }
  function paintCart() {
    var n = 0, sum = 0; cart.forEach(function (l) { n += l.qty; sum += l.qty * l.price; });
    doc.querySelectorAll("[data-cart-count]").forEach(function (b) { b.textContent = n; b.hidden = !n; });
    doc.querySelectorAll("[data-cart-open]").forEach(function (b) { if (b.id !== "cartbar") b.setAttribute("aria-label", n ? "Open cart, " + n + (n === 1 ? " item" : " items") : "Open cart"); });
    $("cartbar").hidden = !n; $("cartbarText").textContent = "View cart \u00b7 " + n + (n === 1 ? " item" : " items"); $("cartbarTotal").textContent = money(sum);
    root.classList.toggle("has-cart", !!n);
    $("cartEmpty").hidden = !!n; $("cartSum").textContent = money(sum); $("cartClear").hidden = !n; $("cartGo").classList.toggle("is-off", !n);
    list.textContent = "";
    cart.forEach(function (l, k) {
      var li = el("li", "line"), main = el("div", "line__main"), q = el("div", "qty qty--sm"), less = el("button"), more = el("button"), rm = el("button", "line__rm");
      main.appendChild(el("b", "", l.name)); if (l.note) main.appendChild(el("small", "", l.note)); main.appendChild(el("span", "line__each", money(l.price) + " each"));
      less.type = more.type = rm.type = "button"; less.dataset.line = more.dataset.line = rm.dataset.line = k; less.dataset.by = "-1"; more.dataset.by = "1"; rm.dataset.by = "0";
      less.setAttribute("aria-label", "One less " + l.name); more.setAttribute("aria-label", "One more " + l.name); rm.setAttribute("aria-label", "Remove " + l.name);
      less.appendChild(icon("minus")); more.appendChild(icon("plus")); rm.appendChild(icon("trash"));
      q.appendChild(less); q.appendChild(el("output", "", l.qty)); q.appendChild(more);
      li.appendChild(main); li.appendChild(q); li.appendChild(el("b", "line__sum", money(l.qty * l.price))); li.appendChild(rm); list.appendChild(li);
    });
  }
  function saveCart() { try { localStorage.setItem("gs-cart", JSON.stringify(cart)); } catch (e) {} paintCart(); }
  function toast(text) {
    toastEl.textContent = ""; toastEl.appendChild(icon("check")); toastEl.appendChild(el("span", "", text));
    var b = el("button", "", "View cart"); b.type = "button"; b.setAttribute("data-cart-open", ""); toastEl.appendChild(b);
    toastEl.hidden = false; toastEl.classList.remove("is-in"); void toastEl.offsetWidth; toastEl.classList.add("is-in");
    clearTimeout(toastT); toastT = setTimeout(function () { toastEl.hidden = true; }, 4200);
  }
  function addLine(key, name, note, price, qty) {
    var f = null; cart.forEach(function (l) { if (l.key === key) f = l; });
    if (f) f.qty += qty; else cart.push({ key: key, name: name, note: note, price: price, qty: qty });
    saveCart(); toast("Added: " + (qty > 1 ? qty + " \u00d7 " : "") + name + (note ? ", " + note.split(" \u00b7 ")[0] : ""));
    doc.querySelectorAll(".cartbtn, .cartbar").forEach(function (b) { b.classList.remove("bump"); void b.offsetWidth; b.classList.add("bump"); });
  }
  function addItem(id, size, qty) {
    var it = DATA.items && DATA.items[id]; if (!it) return;
    if (it.tops) { var sz = DATA.sizes[size == null ? 2 : size]; addLine(id + "|" + sz.name, it.name, sz.name + " \u00b7 " + sz.inch, sz.price, qty || 1); }
    else addLine(id, it.name, it.note || "", it.price, qty || 1);
  }
  function openCart() { if (!dlg) return; if (dlg.showModal) { if (!dlg.open) dlg.showModal(); } else dlg.setAttribute("open", ""); }
  function closeCart() { if (dlg.close) dlg.close(); else dlg.removeAttribute("open"); }
  if (dlg) {
    dlg.addEventListener("click", function (e) { if (e.target === dlg) closeCart(); });      // a tap outside the sheet closes it
    list.addEventListener("click", function (e) {
      var b = e.target.closest("[data-line]"); if (!b) return; var l = cart[+b.dataset.line], by = +b.dataset.by; if (!l) return;
      if (by === 0 || l.qty + by < 1) cart.splice(+b.dataset.line, 1); else l.qty += by; saveCart();
    });
    $("cartClear").addEventListener("click", function () { cart = []; saveCart(); });
    paintCart();
  }

  // ---------- now batting: pick a pizza, turn it, choose a size ----------
  var deck = { id: "grand-slam", size: 2, qty: 1, view: "angle" }, picks = doc.querySelectorAll(".pick");
  function deckTops() { var it = DATA.items[deck.id]; return it && it.tops ? it.tops : ["pepperoni"]; }
  function paintDeck(swap) {
    var it = DATA.items && DATA.items[deck.id]; if (!it || !$("deckName")) return;
    $("deckName").textContent = it.name; $("deckDesc").textContent = it.desc; $("deckNum").textContent = it.no;
    var tag = $("deckTag"); tag.textContent = it.tag; tag.className = "tag " + (it.tcls || "");
    var on = $("deckOn"); on.textContent = ""; it.on.forEach(function (x) { on.appendChild(el("li", "", x)); });
    $("deckQty").textContent = deck.qty; $("deckPrice").textContent = money(DATA.sizes[deck.size].price * deck.qty);
    picks.forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.pick === deck.id)); });
    if (swap) { var im = $("deckImg"); im.src = "img/" + it.img + "-800.webp"; var st = $("deckStage"); st.classList.remove("swap"); void st.offsetWidth; st.classList.add("swap"); if (scene && target === "deck") scene.build(deckTops()); }
  }
  function pick(id) { if (!DATA.items[id] || !DATA.items[id].tops) return; deck.id = id; deck.qty = 1; paintDeck(true); }
  picks.forEach(function (b) { b.addEventListener("click", function () { pick(b.dataset.pick); }); });
  doc.querySelectorAll('input[name="size"]').forEach(function (r) { r.addEventListener("change", function () { deck.size = +r.value; paintDeck(false); }); });
  doc.querySelectorAll("[data-qty]").forEach(function (b) { b.addEventListener("click", function () { deck.qty = Math.max(1, deck.qty + +b.dataset.qty); paintDeck(false); }); });
  var viewBtns = doc.querySelectorAll("[data-view]");
  viewBtns.forEach(function (b) { b.addEventListener("click", function () {
    deck.view = b.dataset.view; viewBtns.forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); }); if (scene && target === "deck") scene.view(deck.view);
  }); });

  // ---------- build your pizza: works on its own; the 3D pie listens in when it is there ----------
  var BASE = DATA.base || 17.99, EACH = DATA.each || 2, picked = ["pepperoni"], target = "stage";
  var tops = doc.querySelectorAll(".top"), total = $("billTotal");
  function bill(first) {
    var k = picked.length; $("billTops").textContent = k + (k === 1 ? " topping" : " toppings"); $("billTopsPrice").textContent = money(k * EACH);
    total.textContent = money(BASE + k * EACH); if (!first) { total.classList.remove("bump"); void total.offsetWidth; total.classList.add("bump"); }
    if (scene && target === "build") scene.build(picked);
  }
  tops.forEach(function (b) { b.addEventListener("click", function () {
    var k = b.dataset.top, on = b.getAttribute("aria-pressed") !== "true"; b.setAttribute("aria-pressed", String(on));
    picked = picked.filter(function (x) { return x !== k; }); if (on) picked.push(k); bill();
  }); });

  function addCustom() {
    var names = picked.map(function (k) { return DATA.topNames[k] || k; });
    addLine("custom|" + picked.slice().sort().join("+"), "Your pizza", "Large \u00b7 " + (names.length ? names.join(", ") : "cheese only"), BASE + picked.length * EACH, 1);
  }
  // ---------- every add, details and cart button on the page ----------
  doc.addEventListener("click", function (e) {
    var a = e.target.closest("[data-add], [data-detail], [data-cart-open], [data-cart-close], [data-now], #deckAdd, #buildAdd"); if (!a) return;
    if (a.hasAttribute("data-now")) { addCustom(); return; }       // adds this pizza, then the link goes on to the order page
    if (a.hasAttribute("data-cart-open")) { openCart(); return; }
    if (a.hasAttribute("data-cart-close")) { closeCart(); return; }
    e.preventDefault();
    if (a.id === "deckAdd") addItem(deck.id, deck.size, deck.qty);
    else if (a.id === "buildAdd") addCustom();
    else if (a.dataset.add) addItem(a.dataset.add);
    else if (a.dataset.detail) { pick(a.dataset.detail); $("ondeck").scrollIntoView({ behavior: calm ? "auto" : "smooth", block: "start" }); }
  });

  // story chips light up as their toppings land
  var chips = doc.querySelectorAll("#drops a");
  function onStep(step) { chips.forEach(function (a) { a.classList.toggle("is-on", +a.dataset.step <= step); }); }

  // the 3D pie: only for visitors picked in <head>, only after the page has loaded and gone quiet
  function fallback() { root.classList.remove("gl-on", "gl-build", "gl-deck"); if (scene) { try { scene.stop(); } catch (e) {} } scene = null; $("views").hidden = true; $("deckHint").hidden = true; }
  function start3d() {
    var hosts = { stage: $("gl"), deck: $("glDeck"), build: $("glBuild") }, stage = $("stage"), seen = { deck: false, build: false }, lastSeen = "";
    performance.mark("gs-load");
    import("./js/scene.js?v=5").then(function (m) {
      if (!m.supported()) return;
      performance.mark("gs-init");
      return m.init({ host: hosts.stage, stage: stage, onStep: onStep, onFail: fallback, onReady: function () { root.classList.add("gl-on"); $("views").hidden = false; $("deckHint").hidden = false; performance.mark("gs-first-frame"); } });
    }).then(function (sc) {
      if (!sc) return; scene = sc; performance.mark("gs-init-done"); window.__gs = scene;
      // one canvas for the whole page: it moves to whichever 3D spot is on screen
      function place() {
        var t = seen[lastSeen] ? lastSeen : seen.build ? "build" : seen.deck ? "deck" : "stage"; if (!scene || t === target) return; target = t;
        root.classList.toggle("gl-build", t === "build"); root.classList.toggle("gl-deck", t === "deck");
        scene.build(t === "deck" ? deckTops() : picked); scene.view(t === "deck" ? deck.view : "angle"); scene.mount(hosts[t], t === "stage" ? "stage" : "build");
      }
      ["deck", "build"].forEach(function (k) {
        new IntersectionObserver(function (e) { seen[k] = e[e.length - 1].isIntersecting; if (seen[k]) lastSeen = k; place(); }, { rootMargin: "-18% 0px -18% 0px" }).observe(hosts[k]);
        // drag sideways on the pizza to turn it
        var box = hosts[k].parentNode, x0 = null;
        box.addEventListener("pointerdown", function (e) { if (e.target.closest("button")) return; x0 = e.clientX; });
        box.addEventListener("pointermove", function (e) { if (x0 == null || !scene || target !== k) return; scene.turn((e.clientX - x0) * 0.011); x0 = e.clientX; });
        ["pointerup", "pointerleave", "pointercancel"].forEach(function (n) { box.addEventListener(n, function () { x0 = null; }); });
      });
    }).catch(fallback);
  }
  bill(true); paintDeck(false);
  if (root.classList.contains("want3d") && !calm) {
    var kick = function () { (window.requestIdleCallback || function (f) { setTimeout(f, 200); })(start3d, { timeout: 1500 }); };
    if (doc.readyState === "complete") kick(); else window.addEventListener("load", kick, { once: true });
  }
})();
