import glob, os, sys
from playwright.sync_api import sync_playwright
chrome = sorted(glob.glob(os.path.expanduser(r'~\AppData\Local\ms-playwright\chromium-*\chrome-win*\chrome.exe')))[-1]
out = "research/v4"; os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=chrome, headless=False, args=["--headless=new"])
    for name, w, h, mob in (("m", 390, 844, True), ("t", 768, 1024, True), ("d", 1440, 900, False)):
        ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=mob, has_touch=mob); pg = ctx.new_page()
        errs = []; pg.on("console", lambda m: m.type == "error" and errs.append(m.text)); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("http://localhost:8800/"); pg.add_style_tag(content="html{scroll-behavior:auto!important}")
        pg.wait_for_function("document.documentElement.classList.contains('gl-on')", timeout=20000); pg.wait_for_timeout(800)
        pg.evaluate("document.getElementById('lineup').scrollIntoView()"); pg.wait_for_timeout(900); pg.screenshot(path=f"{out}/{name}-1-cards.png")
        pg.click('[data-add="wings"]'); pg.wait_for_timeout(300)
        pg.click('[data-detail="bases-loaded"]'); pg.wait_for_timeout(2600); pg.screenshot(path=f"{out}/{name}-2-deck.png")
        pg.click('[data-pick="barn-burner"]'); pg.click('[data-view="close"]'); pg.wait_for_timeout(2400); pg.screenshot(path=f"{out}/{name}-3-close.png")
        pg.click('[data-view="top"]'); pg.click('[data-pick="going-yard"]'); pg.check('input[name="size"][value="3"]', force=True); pg.click('[data-qty="1"]'); pg.wait_for_timeout(2200)
        pg.evaluate("document.getElementById('deckAdd').scrollIntoView({block:'center'})"); pg.wait_for_timeout(600); pg.click('#deckAdd'); pg.wait_for_timeout(500); pg.screenshot(path=f"{out}/{name}-4-added.png")
        pg.evaluate("document.getElementById('buildAdd').scrollIntoView({block:'center'})"); pg.wait_for_timeout(900); pg.click('.top[data-top="olive"]'); pg.click('#buildAdd'); pg.wait_for_timeout(300)
        pg.click('.cartbtn'); pg.wait_for_timeout(700); pg.screenshot(path=f"{out}/{name}-5-cart.png")
        print(name, "errors", errs, "| class", pg.evaluate("document.documentElement.className"), "| sum", pg.inner_text("#cartSum"), "| lines", pg.locator("#cartList .line").count(), "| overflow", pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth"))
        ctx.close()
    b.close()
