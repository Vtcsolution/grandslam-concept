"""Full-page pictures of the concept at the four widths. Use: python shots.py"""
import glob, os, pathlib
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).parent
OUT = HERE / "screenshots"; OUT.mkdir(exist_ok=True)
shells = sorted(glob.glob(os.path.expanduser(r'~\AppData\Local\ms-playwright\chromium_headless_shell-*\*\chrome-headless-shell.exe')))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=shells[-1])
    for w, h, name in ((375, 812, "mobile-375"), (768, 1024, "tablet-768"), (1280, 800, "desktop-1280"), (1440, 900, "desktop-1440")):
        ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2 if w < 800 else 1, reduced_motion="reduce")
        pg = ctx.new_page()
        pg.clock.set_fixed_time("2026-12-18T20:30:00Z")   # a Friday lunchtime in Vista, so the pictures show the place open
        pg.goto((HERE / "site" / "index.html").as_uri()); pg.wait_for_timeout(500)
        pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
        over = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        pg.screenshot(path=str(OUT / f"{name}-top.png"))
        # in a whole-page picture a bar fixed to the screen would sit in the middle of the page: it is shown in the "top" picture instead
        pg.add_style_tag(content=".dock{display:none!important}.head{position:static!important}body{padding-bottom:0!important}")
        pg.screenshot(path=str(OUT / f"{name}-full.png"), full_page=True)
        print(name, "sideways overflow:", over, "height:", pg.evaluate("document.documentElement.scrollHeight"))
        ctx.close()
    b.close()
