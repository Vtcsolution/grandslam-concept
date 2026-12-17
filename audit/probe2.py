"""Phone only: how long the loader covers the page, when a pop-up shows, and the taps needed to reach ordering."""
import glob, os, json, sys, pathlib, time
from playwright.sync_api import sync_playwright
OUT = pathlib.Path(__file__).parent
shells = sorted(glob.glob(os.path.expanduser(r'~\AppData\Local\ms-playwright\chromium_headless_shell-*\*\chrome-headless-shell.exe')))
UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
COVER = """() => { const vw = innerWidth, vh = innerHeight, out = [];
  for (const el of document.querySelectorAll('body *')) { const s = getComputedStyle(el);
    if (s.position !== 'fixed' || s.display === 'none' || s.visibility === 'hidden' || +s.opacity < 0.05) continue;
    const r = el.getBoundingClientRect(); const w = Math.max(0, Math.min(r.right, vw) - Math.max(r.left, 0)), h = Math.max(0, Math.min(r.bottom, vh) - Math.max(r.top, 0));
    const share = Math.round(100 * w * h / (vw * vh)); if (share >= 15) out.push({ share, id: el.id, cls: String(el.className).slice(0, 70), text: el.innerText.trim().replace(/\\s+/g, ' ').slice(0, 90) }); }
  return out; }"""
out = {"runs": []}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=shells[-1])
    for run in range(3):
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, user_agent=UA)
        pg = ctx.new_page(); t0 = time.time()
        pg.goto("https://grandslamvista.com/", wait_until="commit", timeout=60000); commit = time.time() - t0
        seen = None; gone = None; popup = None
        while time.time() - t0 < 60:
            try: cov = pg.evaluate(COVER)
            except Exception: cov = []
            t = time.time() - t0
            pre = [c for c in cov if "preloader" in (c["id"] + c["cls"])]
            if pre and seen is None: seen = t
            if seen is not None and not pre and gone is None:
                gone = t
                if run == 0: pg.screenshot(path=str(OUT / "screenshots" / "before-mobile-after-loader.jpg"), type="jpeg", quality=75)
            others = [c for c in cov if "preloader" not in (c["id"] + c["cls"]) and c["share"] >= 30]
            if others and popup is None:
                popup = {"t": round(t, 1), "what": others}
                if run == 0: pg.screenshot(path=str(OUT / "screenshots" / "before-mobile-popup.jpg"), type="jpeg", quality=75)
            if run == 0 and seen is not None and gone is None and not os.path.exists(OUT / "screenshots" / "before-mobile-loader.jpg") and t - seen > 1.5:
                pg.screenshot(path=str(OUT / "screenshots" / "before-mobile-loader.jpg"), type="jpeg", quality=75)
            if gone is not None and t - gone > 6 and t - gone < 6.5: pg.mouse.wheel(0, 900)
            pg.wait_for_timeout(200)
        out["runs"].append({"commit": round(commit, 1), "loader_first_seen": seen and round(seen, 1), "loader_gone": gone and round(gone, 1), "popup": popup})
        print(out["runs"][-1])
        if False:
            # taps to order, from the top of the page
            pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(500)
            steps = []
            vis = "els => els.filter(e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 0 && r.height > 0 && r.top < innerHeight && r.bottom > 0 && r.left >= 0 && r.right <= innerWidth + 1 && s.visibility !== 'hidden'; }).map(e => e.innerText.trim().slice(0,30))"
            steps.append({"order links on first screen": pg.eval_on_selector_all("a[href*='/order']", vis)})
            tog = pg.query_selector(".elementor-menu-toggle, [aria-label*='Menu' i][role=button], .menu-toggle, button[aria-label*='menu' i]")
            if tog:
                tog.click(force=True); pg.wait_for_timeout(1200)
                steps.append({"after opening the menu (tap 1)": pg.eval_on_selector_all("a[href*='/order']", vis)})
                pg.screenshot(path=str(OUT / "screenshots" / "before-mobile-menu-open.jpg"), type="jpeg", quality=75)
            else: steps.append("no menu button found")
            pg.goto("https://grandslamvista.com/order/", wait_until="load", timeout=60000); pg.wait_for_timeout(9000)
            pg.screenshot(path=str(OUT / "screenshots" / "before-mobile-order-page.jpg"), type="jpeg", quality=75)
            steps.append({"order page first screen text": pg.evaluate("document.body.innerText.trim().replace(/\\s+/g,' ').slice(0,300)"), "covering": pg.evaluate(COVER)})
            out["taps"] = steps; print(json.dumps(steps, ensure_ascii=False)[:1500])
        ctx.close()
    b.close()
json.dump(out, open(OUT / "data" / "before-loader.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
