# real-time screen recordings of the live page (3D in the worker, real clock)
import glob, os, sys, subprocess, shutil, time, base64
from playwright.sync_api import sync_playwright
chrome = sorted(glob.glob(os.path.expanduser(r'~\AppData\Local\ms-playwright\chromium-*\chrome-win*\chrome.exe')))[-1]
OUT = "deliverables"; TMP = "research/rec-order"; shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP)
GLIDE = """async ([to, ms]) => { const from = scrollY, t0 = performance.now(); await new Promise((done) => { (function step(t) { const k = Math.min(1, (t - t0) / ms), e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2; scrollTo(0, from + (to - from) * e); k < 1 ? requestAnimationFrame(step) : done(); })(t0); }); }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=chrome, headless=False, args=["--headless=new"])
    for name, w, h, mob in (("desktop", 1280, 720, False), ("mobile", 390, 844, True)):
        ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=mob, has_touch=mob)
        pg = ctx.new_page(); t0 = time.time(); frames = []
        cdp = ctx.new_cdp_session(pg)
        def got(e, frames=frames, cdp=cdp):
            frames.append((e["metadata"]["timestamp"], base64.b64decode(e["data"])))
            try: cdp.send("Page.screencastFrameAck", {"sessionId": e["sessionId"]})
            except Exception: pass
        cdp.on("Page.screencastFrame", got)
        pg.goto("http://localhost:8800/"); pg.evaluate("localStorage.setItem('gs-cart', JSON.stringify([{key:'bases-loaded|Large',name:'Bases Loaded',note:'Large \u00b7 14 in',price:24.99,qty:1}]))")
        pg.goto("http://localhost:8800/order.html"); pg.add_style_tag(content="html{scroll-behavior:auto!important}")
        cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": w, "maxHeight": h, "everyNthFrame": 1})
        pg.wait_for_function("document.documentElement.classList.contains('gl-order')", timeout=20000); start = time.time() - t0; pg.wait_for_timeout(50); n0 = max(0, len(frames) - 12)
        pg.wait_for_timeout(2200); pg.click('[data-add="wings"]'); pg.wait_for_timeout(1300)
        pg.evaluate("document.getElementById('oNext').scrollIntoView({block: 'center', behavior: 'smooth'})"); pg.wait_for_timeout(900); pg.click("#oNext"); pg.wait_for_timeout(1300)
        pg.check('input[name="way"][value="delivery"]', force=True); pg.wait_for_timeout(600); pg.type("#oAddr", "123 Sample St", delay=45); pg.wait_for_timeout(500)
        pg.evaluate("document.getElementById('oNext').scrollIntoView({block: 'center', behavior: 'smooth'})"); pg.wait_for_timeout(700); pg.click("#oNext"); pg.wait_for_timeout(1200)
        pg.type("#oName", "Sam Tester", delay=45); pg.type("#oPhone", "760 555 0100", delay=40); pg.wait_for_timeout(300)
        pg.evaluate("document.getElementById('oNext').scrollIntoView({block: 'center', behavior: 'smooth'})"); pg.wait_for_timeout(700); pg.check('input[name="tip"][value="15"]', force=True); pg.wait_for_timeout(700); pg.click("#oNext"); pg.wait_for_timeout(1800)
        pg.evaluate("document.getElementById('oNext').scrollIntoView({block: 'center', behavior: 'smooth'})"); pg.wait_for_timeout(900); pg.click("#oNext"); pg.wait_for_timeout(3000)
        pg.evaluate("document.getElementById('track').scrollIntoView({block: 'center', behavior: 'smooth'})"); pg.wait_for_timeout(10500); total = time.time() - t0
        cdp.send("Page.stopScreencast"); pg.wait_for_timeout(200); ctx.close()
        fr = frames[n0:]; d0 = f"{TMP}/{name}"; os.makedirs(d0)
        with open(f"{d0}/list.txt", "w") as f:
            for k, (ts, data) in enumerate(fr):
                open(f"{d0}/{k:05d}.jpg", "wb").write(data); dur = (fr[k + 1][0] - ts) if k + 1 < len(fr) else 0.5
                f.write(f"file '{k:05d}.jpg'\nduration {max(0.001, dur):.4f}\n")
            f.write(f"file '{len(fr) - 1:05d}.jpg'\n")
        span_s = fr[-1][0] - fr[0][0]; print(name, "frames", len(fr), "over", round(span_s, 1), "s =", round(len(fr) / span_s, 1), "fps captured")
        out = f"{OUT}/recording-order-{name}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{d0}/list.txt", "-vf", "fps=30,scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "slow", "-movflags", "+faststart", "-an", out], check=True)
        d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip()
        print(name, "3D showed at", round(start, 1), "s | clip", d, "s |", os.path.getsize(out) // 1024, "KB")
    b.close()
