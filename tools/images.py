"""Cuts the chosen photos to the sizes the page uses and saves each as AVIF and WebP."""
import pathlib, subprocess, json
from PIL import Image, ImageEnhance, ImageFilter
ROOT = pathlib.Path(__file__).resolve().parents[1]; SRC = ROOT / "research" / "stock" / "full"; OUT = ROOT / "site" / "img"; OUT.mkdir(exist_ok=True)
# name: (source, ratio w/h, focus x, focus y, widths, look)
JOBS = {
  "stadium": ("stadium", 16 / 10, .5, .35, (720, 1440), "night"),
  "stadium-tall": ("stadium", 3 / 4, .42, .3, (480, 820), "night"),
  "pie-grand-slam": ("meat", 4 / 3, .5, .5, (420, 800), "food"),
  "pie-bases-loaded": ("combo", 4 / 3, .62, .62, (420, 800), "food"),
  "pie-going-yard": ("veggie", 4 / 3, .68, .5, (420, 800), "food"),
  "pie-barn-burner": ("pep3", 4 / 3, .5, .5, (420, 800), "food"),
  "pie-fowl-ball": ("chicken", 4 / 3, .5, .5, (420, 800), "food"),
  "wings": ("wings", 4 / 3, .55, .6, (420, 800), "food"),
  "taps": ("beer", 16 / 9, .6, .5, (640, 1024), "food"),
  "catering": ("spicy", 4 / 5, .5, .55, (480, 800), "food"),
}
sizes = {}
for name, (src, ratio, fx, fy, widths, look) in JOBS.items():
    im = Image.open(SRC / f"{src}.jpg").convert("RGB"); w, h = im.size
    cw, ch = (w, w / ratio) if w / h < ratio else (h * ratio, h)
    x = min(max(fx * w - cw / 2, 0), w - cw); y = min(max(fy * h - ch / 2, 0), h - ch)
    im = im.crop((int(x), int(y), int(x + cw), int(y + ch)))
    if look == "night":
        im = ImageEnhance.Brightness(im).enhance(.82); im = ImageEnhance.Color(im).enhance(.9)
    else:
        im = ImageEnhance.Color(im).enhance(1.08); im = ImageEnhance.Contrast(im).enhance(1.04)
    for wd in widths:
        hd = round(wd / ratio); r = im.resize((wd, hd), Image.LANCZOS)
        if look == "night" and wd > im.width: r = r.filter(ImageFilter.GaussianBlur(1.2))
        base = OUT / f"{name}-{wd}"; r.save(f"{base}.webp", quality=74 if look == "food" else 62, method=6)
        r.save(f"{base}.png")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{base}.png", "-c:v", "libaom-av1", "-still-picture", "1", "-crf", "30" if look == "food" else "36", "-cpu-used", "4", "-pix_fmt", "yuv420p", f"{base}.avif"], check=True)
        (OUT / f"{name}-{wd}.png").unlink()
        sizes[f"{name}-{wd}"] = (wd, hd, (OUT / f"{name}-{wd}.avif").stat().st_size // 1024, (OUT / f"{name}-{wd}.webp").stat().st_size // 1024)
for k, v in sizes.items(): print(k, v)
