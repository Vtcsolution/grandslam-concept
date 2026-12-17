import glob, os, pathlib
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).parent
shells = sorted(glob.glob(os.path.expanduser(r'~\AppData\Local\ms-playwright\chromium_headless_shell-*\*\chrome-headless-shell.exe')))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=shells[-1])
    for name, out in (("before-after", "Grand-Slam-Before-vs-After"), ("how-we-work", "How-we-turn-AI-mockups-into-finished-sites")):
        pg = b.new_page(viewport={"width": 816, "height": 1056}, device_scale_factor=2)
        pg.goto((HERE / f"{name}.html").as_uri()); pg.wait_for_timeout(600)
        over = pg.evaluate("(() => { const p = document.querySelector('.page'); return p.scrollHeight - p.clientHeight; })()")
        pg.pdf(path=str(HERE / f"{out}.pdf"), format="Letter", print_background=True)
        pg.screenshot(path=str(HERE / f"{out}.png"))
        print(name, "overflow px:", over)
    b.close()
