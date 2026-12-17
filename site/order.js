// Grand Slam Pizza concept: the order page. Everything stays in this browser; nothing is sent, nothing is charged.
(function () {
  "use strict";
  var doc = document, root = doc.documentElement, $ = function (id) { return doc.getElementById(id); };
  var calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var DATA = {}; try { DATA = JSON.parse($("menuData").textContent); } catch (e) {}
  var money = function (n) { return "$" + n.toFixed(2); };
  var TAX = 0.08, FEE = 3.99;                                   // sample numbers, marked as samples on the page
  var cart = []; try { cart = JSON.parse(localStorage.getItem("gs-cart") || "[]") || []; } catch (e) {}
  var S = { step: 0, way: "pickup", when: "asap", tip: 0, pay: "counter", placed: false }, scene = null;

  function el(tag, cls, text) { var x = doc.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; }
  function icon(n) { var ns = "http://www.w3.org/2000/svg", sv = doc.createElementNS(ns, "svg"), u = doc.createElementNS(ns, "use"); sv.setAttribute("class", "i"); sv.setAttribute("aria-hidden", "true"); u.setAttribute("href", "#i-" + n); sv.appendChild(u); return sv; }
  function val(name) { var r = doc.querySelector('input[name="' + name + '"]:checked'); return r ? r.value : ""; }
  function totals() {
    var n = 0, sub = 0; cart.forEach(function (l) { n += l.qty; sub += l.qty * l.price; });
    var fee = S.way === "delivery" && n ? FEE : 0, tax = sub * TAX, tip = sub * S.tip / 100;
    return { n: n, sub: sub, fee: fee, tax: tax, tip: tip, total: sub + fee + tax + tip };
  }
  // which toppings the 3D pizza shows: the first pizza in the order
  function tops() {
    for (var k = 0; k < cart.length; k++) {
      var id = cart[k].key.split("|")[0], it = DATA.items[id];
      if (it && it.tops) return it.tops;
      if (id === "custom") return (cart[k].key.split("|")[1] || "").split("+").filter(Boolean);
    }
    return ["pepperoni"];
  }

  // ---------- the order and the summary ----------
  function paint() {
    var t = totals(), list = $("oList"), sum = $("sumItems");
    list.textContent = ""; sum.textContent = ""; $("oEmpty").hidden = !!t.n;
    cart.forEach(function (l, k) {
      var li = el("li", "line"), main = el("div", "line__main"), q = el("div", "qty qty--sm"), less = el("button"), more = el("button"), rm = el("button", "line__rm");
      main.appendChild(el("b", "", l.name)); if (l.note) main.appendChild(el("small", "", l.note)); main.appendChild(el("span", "line__each", money(l.price) + " each"));
      less.type = more.type = rm.type = "button"; less.dataset.line = more.dataset.line = rm.dataset.line = k; less.dataset.by = "-1"; more.dataset.by = "1"; rm.dataset.by = "0";
      less.setAttribute("aria-label", "One less " + l.name); more.setAttribute("aria-label", "One more " + l.name); rm.setAttribute("aria-label", "Remove " + l.name);
      less.appendChild(icon("minus")); more.appendChild(icon("plus")); rm.appendChild(icon("trash"));
      q.appendChild(less); q.appendChild(el("output", "", l.qty)); q.appendChild(more);
      li.appendChild(main); li.appendChild(q); li.appendChild(el("b", "line__sum", money(l.qty * l.price))); li.appendChild(rm); list.appendChild(li);
      var si = el("li"); si.appendChild(el("span", "", l.qty + " × " + l.name)); si.appendChild(el("b", "", money(l.qty * l.price))); sum.appendChild(si);
    });
    if (!t.n) sum.appendChild(el("li", "osum__none", "No items yet"));
    $("sumSub").textContent = money(t.sub); $("sumTax").textContent = money(t.tax); $("sumTotal").textContent = money(t.total);
    $("sumFeeRow").hidden = !t.fee; $("sumFee").textContent = money(t.fee); $("sumTipRow").hidden = !t.tip; $("sumTip").textContent = money(t.tip);
    var next = $("oNext"); next.textContent = ""; next.appendChild(doc.createTextNode(S.step === 3 ? "Place order · " + money(t.total) : "Continue")); next.appendChild(icon("arrow"));
    if (scene) scene.build(tops());
  }
  function save() { try { localStorage.setItem("gs-cart", JSON.stringify(cart)); } catch (e) {} paint(); }
  var toastEl = $("toast"), toastT = 0;
  function toast(text) { toastEl.textContent = ""; toastEl.appendChild(icon("check")); toastEl.appendChild(el("span", "", text)); toastEl.hidden = false; toastEl.classList.remove("is-in"); void toastEl.offsetWidth; toastEl.classList.add("is-in"); clearTimeout(toastT); toastT = setTimeout(function () { toastEl.hidden = true; }, 2600); }
  function add(id) {
    var it = DATA.items[id]; if (!it) return; var key, name = it.name, note, price;
    if (it.tops) { var sz = DATA.sizes[2]; key = id + "|" + sz.name; note = sz.name + " · " + sz.inch; price = sz.price; } else { key = id; note = it.note || ""; price = it.price; }
    var f = null; cart.forEach(function (l) { if (l.key === key) f = l; });
    if (f) f.qty += 1; else cart.push({ key: key, name: name, note: note, price: price, qty: 1 });
    $("oNavErr").hidden = true; save(); toast("Added: " + name);
  }
  doc.addEventListener("click", function (e) {
    var a = e.target.closest("[data-add]"); if (a) { add(a.dataset.add); return; }
    var b = e.target.closest("[data-line]"); if (!b) return; var l = cart[+b.dataset.line], by = +b.dataset.by; if (!l) return;
    if (by === 0 || l.qty + by < 1) cart.splice(+b.dataset.line, 1); else l.qty += by; save();
  });

  // ---------- times, from the listed hours in the restaurant's own time ----------
  function laNow() {
    var p = {}; try { new Intl.DateTimeFormat("en-US", { timeZone: "America/Los_Angeles", weekday: "short", hour: "numeric", minute: "numeric", hour12: false }).formatToParts(new Date()).forEach(function (x) { p[x.type] = x.value; }); } catch (e) { return { day: 1, min: 12 * 60 }; }
    return { day: ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].indexOf(p.weekday), min: (+p.hour % 24) * 60 + +p.minute };
  }
  function clock(m) { var h = Math.floor(m / 60), mm = m % 60; return ((h + 11) % 12 + 1) + ":" + (mm < 10 ? "0" : "") + mm + (h < 12 ? " am" : " pm"); }
  function slots() {
    var close = { 0: 20, 1: 20, 2: 20, 3: 20, 4: 20, 5: 21, 6: 21 }, now = laNow(), sel = $("oSlot"), days = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
    var open = now.min >= 11 * 60 - 30 && now.min < close[now.day] * 60 - 30, day = open ? now.day : (now.min < 11 * 60 ? now.day : (now.day + 1) % 7);
    var from = open ? Math.max(11 * 60 + 15, Math.ceil((now.min + 30) / 15) * 15) : 11 * 60 + 15, label = open || now.min < 11 * 60 ? "Today" : days[day];
    sel.textContent = ""; for (var m = from; m <= close[day] * 60 - 15; m += 15) { var o = el("option", "", label + ", " + clock(m)); o.value = label + ", " + clock(m); sel.appendChild(o); }
    if (!open) { $("asapText").textContent = "We are closed now. First time: " + label.toLowerCase() + " at 11:15 am"; }
    S.open = open; S.first = label + ", 11:15 am";
  }

  // ---------- steps ----------
  var steps = doc.querySelectorAll(".ostep"), marks = doc.querySelectorAll("#steps li");
  var HEAD = [["Step up to the plate", "Four quick steps. Pickup or delivery."], ["Pickup or delivery?", "Choose how and when you want it."], ["Who is it for?", "So we can call your name when it is ready."], ["One last look", "Check it, then place your order."]];
  function show(n, quiet) {
    S.step = n;
    steps.forEach(function (s) { var on = +s.dataset.step === n; s.hidden = !on; s.classList.toggle("is-on", on); });
    marks.forEach(function (m, k) { m.classList.toggle("is-on", k === n); m.classList.toggle("is-done", k < n); if (k === n) m.setAttribute("aria-current", "step"); else m.removeAttribute("aria-current"); });
    $("ohero-h").textContent = HEAD[n][0]; $("oSub").textContent = HEAD[n][1]; $("oBack").hidden = n === 0; $("oNavErr").hidden = true;
    if (n === 3) review($("oRev")); paint();
    if (!quiet) { $("oflow").scrollIntoView({ behavior: calm ? "auto" : "smooth", block: "start" }); var h = steps[n].querySelector("h2"); h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
  }
  function bad(input, err, isBad) { input.setAttribute("aria-invalid", String(isBad)); err.hidden = !isBad; return isBad; }
  function check(n) {
    var msg = "";
    if (n === 0 && !cart.length) msg = "Add at least one thing to your order first.";
    if (n === 1 && S.way === "delivery" && bad($("oAddr"), $("oAddrErr"), $("oAddr").value.trim().length < 5)) msg = "Please fill in the delivery address.";
    if (n === 2) { var a = bad($("oName"), $("oNameErr"), $("oName").value.trim().length < 2), b = bad($("oPhone"), $("oPhoneErr"), $("oPhone").value.replace(/\D/g, "").length < 10); if (a || b) msg = "Please check the marked boxes."; }
    $("oNavErr").textContent = msg; $("oNavErr").hidden = !msg; return !msg;
  }
  function whenText() { return S.when === "later" ? $("oSlot").value : S.open ? "As soon as possible, about " + (S.way === "delivery" ? "35 to 45" : "20 to 25") + " minutes" : S.first; }
  function review(dl) {
    var t = totals(), rows = [
      ["Order", cart.map(function (l) { return l.qty + " × " + l.name + (l.note ? " (" + l.note + ")" : ""); }).join("; ")],
      [S.way === "delivery" ? "Delivery to" : "Pickup at", S.way === "delivery" ? $("oAddr").value.trim() + ($("oApt").value.trim() ? ", " + $("oApt").value.trim() : "") : "1910 Shadowridge Dr #101, Vista, CA 92081"],
      ["When", whenText()], ["Name", $("oName").value.trim()], ["Mobile", $("oPhone").value.trim()],
      ["Payment", S.pay === "card" ? "Card (not taken in this concept)" : S.way === "delivery" ? "Pay at the door" : "Pay at the counter"], ["Total", money(t.total)]];
    if ($("oNote").value.trim()) rows.splice(5, 0, ["Note", $("oNote").value.trim()]);
    dl.textContent = ""; rows.forEach(function (r) { var d = el("div"); d.appendChild(el("dt", "", r[0])); d.appendChild(el("dd", "", r[1])); dl.appendChild(d); });
  }
  $("oNext").addEventListener("click", function () { if (!check(S.step)) return; if (S.step < 3) show(S.step + 1); else place(); });
  $("oBack").addEventListener("click", function () { if (S.step > 0) show(S.step - 1); });
  doc.addEventListener("change", function (e) {
    var n = e.target.name; if (!n) return;
    if (n === "way") { S.way = val("way"); $("addrBox").hidden = S.way !== "delivery"; $("payCounter").textContent = S.way === "delivery" ? "Pay at the door" : "Pay at the counter"; $("asapText").textContent = S.open ? "About " + (S.way === "delivery" ? "35 to 45" : "20 to 25") + " minutes" : $("asapText").textContent; }
    if (n === "when") { S.when = val("when"); $("slotBox").hidden = S.when !== "later"; }
    if (n === "tip") S.tip = +val("tip"); if (n === "pay") S.pay = val("pay");
    paint();
  });

  // a marked box clears as soon as it is corrected
  doc.addEventListener("input", function (e) { var t = e.target; if (t.getAttribute && t.getAttribute("aria-invalid") === "true") { t.setAttribute("aria-invalid", "false"); var er = $(t.id + "Err"); if (er) er.hidden = true; $("oNavErr").hidden = true; } });

  // ---------- placed: the tracker runs the bases ----------
  function place() {
    S.placed = true; var no = "GS-" + (1000 + Math.floor(Math.random() * 9000)), first = $("oName").value.trim().split(" ")[0], t3 = tops();
    $("doneNo").textContent = no; $("doneName").textContent = first ? ", " + first : ""; $("doneEta").textContent = (S.way === "delivery" ? "Delivery: " : "Pickup: ") + whenText() + ".";
    if (S.way === "delivery") { $("trackLast").textContent = "Out for delivery"; $("trackLastSub").textContent = "On the way to your door"; }
    review($("doneRev"));
    $("oflow").hidden = true; $("steps").hidden = true; $("oDone").hidden = false; root.classList.add("is-placed");
    $("oEyebrow").textContent = "Order placed"; $("ohero-h").textContent = "It's going, going…"; $("oSub").textContent = "Watch it round the bases.";
    cart = []; try { localStorage.removeItem("gs-cart"); } catch (e) {}
    window.scrollTo({ top: 0, behavior: calm ? "auto" : "smooth" }); $("done-h").focus({ preventScroll: true });
    if (scene) { scene.build([]); setTimeout(function () { if (scene) scene.build(t3); }, 700); }
    var path = $("trackRun"), ball = $("trackBall"), len = path.getTotalLength(), li = doc.querySelectorAll("#trackSteps li"), at = 0, stops = [0, 25, 50, 100];
    path.style.strokeDasharray = "100"; path.style.strokeDashoffset = "100";
    function put(p) { var pt = path.getPointAtLength(len * p / 100); ball.setAttribute("cx", pt.x); ball.setAttribute("cy", pt.y); path.style.strokeDashoffset = String(100 - p); }
    function go(k) {
      li.forEach(function (x, j) { x.classList.toggle("is-on", j === k); x.classList.toggle("is-done", j < k); });
      var a = at, b = stops[k], t0 = performance.now(), ms = calm ? 1 : (k === 3 ? 2200 : 1300);
      (function step(t) { var u = Math.min(1, (t - t0) / ms), e = u < .5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2; at = a + (b - a) * e; put(at); if (u < 1) requestAnimationFrame(step); else if (k === 3) { $("ohero-h").textContent = "…gone. Home run!"; $("oSub").textContent = S.way === "delivery" ? "Your order is on its way." : "Your order is ready."; $("track").classList.add("is-home"); } })(t0);
      if (k < 3) setTimeout(function () { go(k + 1); }, calm ? 600 : 3600);
    }
    put(0); setTimeout(function () { go(1); }, calm ? 300 : 1800);
  }
  $("doneAgain").addEventListener("click", function () { location.href = "order.html"; });

  // ---------- the 3D pizza: after the page has loaded, in the background ----------
  function start3d() {
    var host = $("glOrder");
    import("./js/scene.js?v=5").then(function (m) {
      if (!m.supported()) return;
      return m.init({ host: host, mode: "build", onFail: function () { root.classList.remove("gl-on", "gl-order"); scene = null; }, onReady: function () { root.classList.add("gl-on", "gl-order"); } });
    }).then(function (sc) {
      if (!sc) return; scene = sc; scene.build(tops());
      var box = $("oStage"), x0 = null;
      box.addEventListener("pointerdown", function (e) { x0 = e.clientX; });
      box.addEventListener("pointermove", function (e) { if (x0 == null || !scene) return; scene.turn((e.clientX - x0) * 0.011); x0 = e.clientX; });
      ["pointerup", "pointerleave", "pointercancel"].forEach(function (n) { box.addEventListener(n, function () { x0 = null; }); });
    }).catch(function () {});
  }
  slots(); show(0, true);
  if (root.classList.contains("want3d") && !calm) {
    var kick = function () { (window.requestIdleCallback || function (f) { setTimeout(f, 200); })(start3d, { timeout: 1500 }); };
    if (doc.readyState === "complete") kick(); else window.addEventListener("load", kick, { once: true });
  }
})();
