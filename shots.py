"""Pictures of the concept. python shots.py [widths...]  ->  screenshots/
For each width: the first screen with the 3D pie landed, two moments of the scroll story, the pizza builder, and the whole page (still-picture version)."""
import glob, os, pathlib, subprocess, sys, time
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).parent; OUT = HERE / "screenshots"; OUT.mkdir(exist_ok=True)
shells = sorted(glob.glob(os.path.expanduser(r'~\AppData\Local\ms-playwright\chromium_headless_shell-*\*\chrome-headless-shell.exe')))
SIZES = {375: (812, "mobile-375"), 768: (1024, "tablet-768"), 1280: (800, "desktop-1280"), 1440: (900, "desktop-1440")}
want = [int(a) for a in sys.argv[1:]] or list(SIZES)
PORT = 8792; BASE = f"http://localhost:{PORT}/"
CLOCK = "window.__T = 0; window.__gsNow = () => window.__T * 1000;"
def run3d(pg, t_from, t_to, step=0.05):
    t = t_from
    while t < t_to: t = min(t_to, t + step); pg.evaluate("(x) => { window.__T = x; window.__gs && window.__gs.frame(); }", t)
srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--directory", str(HERE / "site")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    time.sleep(1.2)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shells[-1], args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        for w in want:
            h, name = SIZES[w]; errs = []
            ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=w < 800, has_touch=w < 800)
            pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:200])); pg.on("console", lambda m: errs.append(m.text[:200]) if m.type == "error" else None)
            pg.clock.set_fixed_time("2026-12-18T20:30:00Z")   # a Friday lunchtime in Vista, so the pictures show the place open
            pg.add_init_script(CLOCK); pg.goto(BASE); pg.add_style_tag(content="html{scroll-behavior:auto!important}"); pg.wait_for_function("window.__gs", timeout=60000); pg.wait_for_timeout(700)
            run3d(pg, 0, 4.2); pg.wait_for_timeout(600); pg.screenshot(path=str(OUT / f"{name}-top.png"), timeout=120000)
            t = 4.2
            for tag, frac in (("story-pull", 0.27), ("story-toppings", 0.93)):
                pg.evaluate("(a) => { const s = document.getElementById('stage'); window.scrollTo(0, s.offsetTop + a * (s.offsetHeight - innerHeight)); }", frac)
                run3d(pg, t, t + 3.5); t += 3.5; pg.wait_for_timeout(500); pg.screenshot(path=str(OUT / f"{name}-{tag}.png"), timeout=120000)
            pg.evaluate("document.getElementById('ondeck').scrollIntoView({block: 'start'})"); pg.wait_for_timeout(700); pg.click('[data-pick="bases-loaded"]')
            run3d(pg, t, t + 3); t += 3; pg.wait_for_timeout(400); pg.screenshot(path=str(OUT / f"{name}-ondeck.png"), timeout=120000)
            pg.evaluate("document.getElementById('build').scrollIntoView({block: 'start'})"); pg.wait_for_timeout(700)
            for k in ("mushroom", "olive", "pepper"): pg.click(f'.top[data-top="{k}"]')
            run3d(pg, t, t + 3); t += 3; pg.wait_for_timeout(500); pg.screenshot(path=str(OUT / f"{name}-build.png"), timeout=120000)
            over = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth"); ctx.close()
            # whole page, still-picture version
            ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, reduced_motion="reduce"); pg = ctx.new_page()
            pg.clock.set_fixed_time("2026-12-18T20:30:00Z"); pg.goto(BASE + "?still"); pg.wait_for_timeout(900)
            pg.add_style_tag(content="*{content-visibility:visible!important}.dock{display:none!important}.head{position:static!important}body{padding-bottom:0!important}")
            for y in range(0, pg.evaluate("document.documentElement.scrollHeight"), 500): pg.evaluate(f"window.scrollTo(0,{y})"); pg.wait_for_timeout(60)
            pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(400)
            # very tall pages are captured in pieces and joined (one picture taller than about 8000 px comes out wrong)
            from PIL import Image; import io
            tall = pg.evaluate("document.documentElement.scrollHeight"); whole = Image.new("RGB", (w, tall)); y0 = 0
            while y0 < tall:
                hh = min(4000, tall - y0); whole.paste(Image.open(io.BytesIO(pg.screenshot(full_page=True, clip={"x": 0, "y": y0, "width": w, "height": hh}, timeout=120000))), (0, y0)); y0 += hh
            whole.save(str(OUT / f"{name}-full.png"))
            print(name, "sideways overflow:", over, "| still overflow:", pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth"), "| height:", pg.evaluate("document.documentElement.scrollHeight"), "| errors:", errs[:3]); ctx.close()
        b.close()
finally:
    srv.terminate()
