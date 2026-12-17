import glob, os
from playwright.sync_api import sync_playwright
chrome = sorted(glob.glob(os.path.expanduser(r'~\AppData\Local\ms-playwright\chromium-*\chrome-win*\chrome.exe')))[-1]
out = "research/v5"; os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=chrome, headless=False, args=["--headless=new"])
    for name, w, h, mob in (("m", 390, 844, True), ("t", 768, 1024, True), ("d", 1440, 900, False)):
        ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=mob, has_touch=mob); pg = ctx.new_page()
        errs = []; pg.on("console", lambda m: m.type == "error" and errs.append(m.text)); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("http://localhost:8800/"); pg.wait_for_timeout(600)
        pg.evaluate("document.getElementById('lineup').scrollIntoView()"); pg.wait_for_timeout(500); pg.click('[data-add="bases-loaded"]'); pg.wait_for_timeout(300)
        href = pg.get_attribute(".dock__main" if mob else ".head__act .btn--red", "href"); pg.goto("http://localhost:8800/" + href)
        pg.add_style_tag(content="html{scroll-behavior:auto!important}")
        pg.wait_for_function("document.documentElement.classList.contains('gl-order')", timeout=20000); pg.wait_for_timeout(1500)
        pg.click('[data-add="wings"]'); pg.wait_for_timeout(600); pg.screenshot(path=f"{out}/{name}-1.png")
        pg.click("#oNext"); pg.wait_for_timeout(700); pg.check('input[name="way"][value="delivery"]', force=True); pg.click("#oNext"); pg.wait_for_timeout(300)
        e1 = pg.is_visible("#oAddrErr"); pg.fill("#oAddr", "123 Sample St"); pg.wait_for_timeout(200); pg.screenshot(path=f"{out}/{name}-2.png"); pg.click("#oNext"); pg.wait_for_timeout(700)
        pg.click("#oNext"); e2 = pg.is_visible("#oNameErr"); pg.fill("#oName", "Sam Tester"); pg.fill("#oPhone", "760 555 0100"); pg.check('input[name="tip"][value="15"]', force=True); pg.wait_for_timeout(200); pg.screenshot(path=f"{out}/{name}-3.png")
        pg.click("#oNext"); pg.wait_for_timeout(700); pg.screenshot(path=f"{out}/{name}-4.png"); total = pg.inner_text("#sumTotal")
        pg.click("#oNext"); pg.wait_for_timeout(2600); pg.screenshot(path=f"{out}/{name}-5.png")
        pg.wait_for_timeout(11500); pg.evaluate("document.getElementById('track').scrollIntoView({block:'center'})"); pg.wait_for_timeout(500); pg.screenshot(path=f"{out}/{name}-6.png")
        print(name, "href", href, "| errors", errs, "| addr err shown", e1, "| name err shown", e2, "| total", total, "| h1", pg.inner_text("#ohero-h"), "| cart left", pg.evaluate("localStorage.getItem('gs-cart')"), "| overflow", pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth"))
        ctx.close()
    b.close()
