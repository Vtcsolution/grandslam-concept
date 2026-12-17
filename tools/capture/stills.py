import glob, os, sys, pathlib, subprocess, time
from playwright.sync_api import sync_playwright
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; IMG = ROOT / "site" / "img"
shells = sorted(glob.glob(os.path.expanduser(r'~\AppData\Local\ms-playwright\chromium_headless_shell-*\*\chrome-headless-shell.exe')))
import shutil; shutil.copy(HERE / "_t3d.html", ROOT / "site" / "_t3d.html")
srv = subprocess.Popen([sys.executable, "-m", "http.server", "8791", "--directory", str(ROOT / "site")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def fade(im, a=0.80, b=0.99):
    """the dark floor under the board fades out before the edge of the picture, so no box shows"""
    import numpy as np
    w, h = im.size; y, x = np.mgrid[0:h, 0:w]; d = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2))
    t = np.clip((d - a) / (b - a), 0, 1); m = 1 - t * t * (3 - 2 * t)
    arr = np.array(im).astype("float32"); arr[..., 3] *= m; return Image.fromarray(arr.astype("uint8"), "RGBA")
def save(im, name, widths):
    im = fade(im)
    for w in widths:
        r = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS); base = IMG / f"{name}-{w}"
        r.save(f"{base}.webp", quality=80, method=6); r.save(f"{base}.png")
        pass  # these keep their see-through background, so WebP only
        os.remove(f"{base}.png"); print(name, w, os.path.getsize(f"{base}.webp") // 1024, "KB webp")
try:
    time.sleep(1.2)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shells[-1], args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        for name, url, w, h, widths in (("pie-still", "_t3d.html?fit=2.75", 1100, 800, (560, 1100)), ("pie-top", "_t3d.html?mode=build&tops=pepperoni", 900, 900, (520, 900))):
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            pg.goto("http://localhost:8791/" + url); pg.wait_for_function("window.__ok === true", timeout=60000); pg.wait_for_timeout(800)
            for k in range(1, 140): pg.evaluate("(x) => { __set(x); api.frame(); }", k * 0.05)
            f = str(HERE / f"{name}.png"); pg.screenshot(path=f, omit_background=True, timeout=180000)
            save(Image.open(f).convert("RGBA"), name, widths); pg.close()
        b.close()
finally:
    srv.terminate(); os.remove(ROOT / "site" / "_t3d.html")
