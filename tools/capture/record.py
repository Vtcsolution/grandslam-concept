# real-time screen recordings of the live page (3D in the worker, real clock)
import glob, os, sys, subprocess, shutil, time, base64
from playwright.sync_api import sync_playwright
chrome = sorted(glob.glob(os.path.expanduser(r'~\AppData\Local\ms-playwright\chromium-*\chrome-win*\chrome.exe')))[-1]
OUT = "deliverables"; TMP = "research/rec"; shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP)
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
        pg.goto("http://localhost:8800/"); pg.add_style_tag(content="html{scroll-behavior:auto!important}")
        cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": w, "maxHeight": h, "everyNthFrame": 1})
        pg.wait_for_function("document.documentElement.classList.contains('gl-on')", timeout=20000); start = time.time() - t0; pg.wait_for_timeout(50); n0 = max(0, len(frames) - 12)
        pg.wait_for_timeout(3600)                                   # the pitch: fly in, land, steam
        top = pg.evaluate("document.getElementById('stage').offsetTop"); span = pg.evaluate("document.getElementById('stage').offsetHeight - innerHeight")
        pg.evaluate(GLIDE, [top + span * .30, 2600]); pg.wait_for_timeout(1200)      # the pull
        pg.evaluate(GLIDE, [top + span * .62, 2000]); pg.wait_for_timeout(300)
        pg.evaluate(GLIDE, [top + span * .93, 3400]); pg.wait_for_timeout(1100)      # toppings land
        dy = pg.evaluate("document.getElementById('ondeck').getBoundingClientRect().top + scrollY") - (56 if mob else 60)
        pg.evaluate(GLIDE, [dy, 1800]); pg.wait_for_timeout(1500)                  # now batting: pick, turn, add
        pg.click('[data-pick="bases-loaded"]'); pg.wait_for_timeout(1700)
        pg.click('[data-view="close"]'); pg.wait_for_timeout(1500)
        pg.click('[data-pick="going-yard"]'); pg.click('[data-view="top"]'); pg.wait_for_timeout(1700)
        pg.click('[data-view="angle"]'); pg.evaluate("document.getElementById('deckAdd').scrollIntoView({block: 'center', behavior: 'smooth'})"); pg.wait_for_timeout(900)
        pg.click('#deckAdd'); pg.wait_for_timeout(1300)
        by = pg.evaluate("document.getElementById('build').getBoundingClientRect().top + scrollY")
        pg.evaluate(GLIDE, [by - (0 if mob else 40), 1500]); pg.wait_for_timeout(700)
        for k in ("sausage", "mushroom", "olive"): pg.click(f'.top[data-top="{k}"]'); pg.wait_for_timeout(1000)
        pg.evaluate("document.getElementById('buildAdd').scrollIntoView({block: 'center', behavior: 'smooth'})"); pg.wait_for_timeout(700)
        pg.click('#buildAdd'); pg.wait_for_timeout(900); pg.click('.cartbtn'); pg.wait_for_timeout(2200); total = time.time() - t0
        cdp.send("Page.stopScreencast"); pg.wait_for_timeout(200); ctx.close()
        fr = frames[n0:]; d0 = f"{TMP}/{name}"; os.makedirs(d0)
        with open(f"{d0}/list.txt", "w") as f:
            for k, (ts, data) in enumerate(fr):
                open(f"{d0}/{k:05d}.jpg", "wb").write(data); dur = (fr[k + 1][0] - ts) if k + 1 < len(fr) else 0.5
                f.write(f"file '{k:05d}.jpg'\nduration {max(0.001, dur):.4f}\n")
            f.write(f"file '{len(fr) - 1:05d}.jpg'\n")
        span_s = fr[-1][0] - fr[0][0]; print(name, "frames", len(fr), "over", round(span_s, 1), "s =", round(len(fr) / span_s, 1), "fps captured")
        out = f"{OUT}/recording-{name}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{d0}/list.txt", "-vf", "fps=30,scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "slow", "-movflags", "+faststart", "-an", out], check=True)
        d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip()
        print(name, "3D showed at", round(start, 1), "s | clip", d, "s |", os.path.getsize(out) // 1024, "KB")
    b.close()
