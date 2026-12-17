# real-clock pictures of the worker version (no manual clock)
import glob, os, sys
from playwright.sync_api import sync_playwright
chrome = sorted(glob.glob(os.path.expanduser(r'~\AppData\Local\ms-playwright\chromium-*\chrome-win*\chrome.exe')))[-1]
out = "research/live"; os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=chrome, headless=False, args=["--headless=new"])
    for name, w, h, mob in (("m", 390, 844, True), ("d", 1440, 900, False)):
        ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=mob, has_touch=mob); pg = ctx.new_page()
        errs = []; pg.on("console", lambda m: m.type == "error" and errs.append(m.text)); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("http://localhost:8800/"); pg.add_style_tag(content="html{scroll-behavior:auto!important}")
        pg.wait_for_function("document.documentElement.classList.contains('gl-on')", timeout=20000); pg.wait_for_timeout(2500)
        pg.screenshot(path=f"{out}/{name}-1-top.png")
        H = pg.evaluate("document.getElementById('stage').offsetHeight - innerHeight")
        for tag, f in (("2-pull", .3), ("3-tops", .95)):
            pg.evaluate("(y) => scrollTo(0, y)", H * f + pg.evaluate("document.getElementById('stage').offsetTop")); pg.wait_for_timeout(2500); pg.screenshot(path=f"{out}/{name}-{tag}.png")
        pg.evaluate("document.getElementById('build').scrollIntoView()"); pg.wait_for_timeout(1500)
        pg.click('.top[data-top="mushroom"]'); pg.click('.top[data-top="olive"]'); pg.wait_for_timeout(2000); pg.screenshot(path=f"{out}/{name}-4-build.png")
        print(name, "errors", errs, "class", pg.evaluate("document.documentElement.className"), "total", pg.inner_text("#billTotal")); ctx.close()
    b.close()
