"""Watches a page load on a phone and a desktop and writes down what covers the screen and when.
Usage: python audit/probe.py <url> <tag>"""
import glob, os, json, sys, pathlib, time
from playwright.sync_api import sync_playwright
URL, TAG = sys.argv[1], sys.argv[2]
OUT = pathlib.Path(__file__).parent
shells = sorted(glob.glob(os.path.expanduser(r'~\AppData\Local\ms-playwright\chromium_headless_shell-*\*\chrome-headless-shell.exe')))
COVER = """() => {
  const vw = innerWidth, vh = innerHeight, out = [];
  for (const el of document.querySelectorAll('body *')) {
    const s = getComputedStyle(el);
    if (s.position !== 'fixed' || s.display === 'none' || s.visibility === 'hidden' || +s.opacity < 0.05 || s.pointerEvents === 'none') continue;
    const r = el.getBoundingClientRect();
    const w = Math.max(0, Math.min(r.right, vw) - Math.max(r.left, 0)), h = Math.max(0, Math.min(r.bottom, vh) - Math.max(r.top, 0));
    const share = Math.round(100 * w * h / (vw * vh));
    if (share >= 25) out.push({ share, id: el.id, cls: String(el.className).slice(0, 90), text: el.innerText.trim().replace(/\\s+/g, ' ').slice(0, 80) });
  }
  return out;
}"""
FACTS = """() => {
  const vis = (el) => { const r = el.getBoundingClientRect(), s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const inView = (el) => { const r = el.getBoundingClientRect(); return vis(el) && r.top < innerHeight && r.bottom > 0 && r.left < innerWidth && r.right > 0; };
  const A = [...document.querySelectorAll('a')];
  const order = A.filter(a => /order/i.test(a.href + a.innerText));
  const sw = [...document.querySelectorAll('.swiper, .swiper-container, .elementor-slides-wrapper, [data-settings*=autoplay]')].map(e => ({ cls: String(e.className).slice(0, 80), settings: (e.getAttribute('data-settings') || e.closest('[data-settings]')?.getAttribute('data-settings') || '').slice(0, 400), slides: e.querySelectorAll('.swiper-slide:not(.swiper-slide-duplicate)').length }));
  const hs = (t) => [...document.querySelectorAll(t)].map(e => e.innerText.trim().replace(/\\s+/g, ' ').slice(0, 70)).filter(Boolean);
  const ld = [...document.querySelectorAll('script[type="application/ld+json"]')].map(s => { try { const d = JSON.parse(s.textContent); return (d['@graph'] || [d]).map(g => g['@type']); } catch (e) { return ['bad json']; } }).flat();
  const imgs = [...document.images];
  const taps = [...document.querySelectorAll('a, button')].filter(vis).map(e => e.getBoundingClientRect()).filter(r => r.width < 44 || r.height < 44).length;
  return { title: document.title, titleLen: document.title.length,
    desc: document.querySelector('meta[name=description]')?.content || '', canonical: document.querySelector('link[rel=canonical]')?.href || '',
    og: document.querySelectorAll('meta[property^="og:"]').length, lang: document.documentElement.lang,
    h1: hs('h1'), h2count: document.querySelectorAll('h2').length, h3count: document.querySelectorAll('h3').length, h2sample: hs('h2').slice(0, 12),
    schema: ld, images: imgs.length, noAlt: imgs.filter(i => !i.getAttribute('alt')).length,
    telLinks: A.filter(a => a.href.startsWith('tel:')).map(a => a.href), mapLinks: A.filter(a => /maps|goo\\.gl/.test(a.href)).map(a => a.href.slice(0, 90)).slice(0, 4),
    addressInText: /Shadowridge/i.test(document.body.innerText), phoneInText: (document.body.innerText.match(/\\(?\\d{3}\\)?[ .-]\\d{3}[ .-]\\d{4}/g) || []).slice(0, 3),
    orderLinks: order.length, orderInFirstScreen: order.filter(inView).map(a => a.innerText.trim().slice(0, 30) + ' -> ' + a.href).slice(0, 6),
    sliders: sw.slice(0, 5), smallTapTargets: taps, domNodes: document.querySelectorAll('*').length, height: document.documentElement.scrollHeight };
}"""
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=shells[-1])
    for tag, w, h, mobile, ua in (("mobile", 390, 844, True, "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"),
                                  ("desktop", 1440, 900, False, "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36")):
        ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2 if mobile else 1, is_mobile=mobile, has_touch=mobile, user_agent=ua)
        pg = ctx.new_page(); t0 = time.time(); log = []
        pg.goto(URL, wait_until="commit", timeout=60000)
        marks = [0.5, 1, 2, 3, 4, 6, 8, 11, 15, 20]
        for m in marks:
            while time.time() - t0 < m: pg.wait_for_timeout(100)
            try: cov = pg.evaluate(COVER)
            except Exception: cov = []
            log.append({"t": round(time.time() - t0, 1), "covering": cov})
            if m in (1, 3, 6, 11, 20): pg.screenshot(path=str(OUT / "screenshots" / f"{TAG}-{tag}-{int(m):02d}s.jpg"), type="jpeg", quality=72)
        facts = pg.evaluate(FACTS)
        pg.screenshot(path=str(OUT / "screenshots" / f"{TAG}-{tag}-full.jpg"), type="jpeg", quality=55, full_page=True)
        res[tag] = {"timeline": log, "facts": facts}
        ctx.close()
    b.close()
json.dump(res, open(OUT / "data" / f"{TAG}-probe.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for tag in res:
    print("==", tag)
    for l in res[tag]["timeline"]: print("  ", l["t"], [(c["share"], (c["id"] or c["cls"])[:50], c["text"][:40]) for c in l["covering"]])
    print(json.dumps(res[tag]["facts"], ensure_ascii=False)[:2600])
