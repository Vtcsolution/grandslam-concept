"""Draws the dishes as flat print-style pictures (SVG) and puts them into site/index.html.
They stand in for the real photos: each one still carries its "photo slot" note."""
import math, pathlib, random, re

def blob(r, x, y, rnd, fill, n=7, wob=.28):
    pts = []
    for i in range(n):
        a = i / n * math.tau
        rr = r * (1 + rnd.uniform(-wob, wob))
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}" + "".join(f"Q{(pts[i][0]+pts[(i+1)%n][0])/2 + rnd.uniform(-2,2):.1f} {(pts[i][1]+pts[(i+1)%n][1])/2 + rnd.uniform(-2,2):.1f} {pts[(i+1)%n][0]:.1f} {pts[(i+1)%n][1]:.1f}" for i in range(n)) + "Z"
    return f'<path d="{d}" fill="{fill}"/>'

def top(kind, x, y, rnd):
    a = rnd.uniform(0, 360)
    g = lambda inner: f'<g transform="translate({x:.1f} {y:.1f}) rotate({a:.0f})">{inner}</g>'
    if kind == "pepperoni":
        return g('<circle r="17" fill="#8f2215"/><circle r="15" fill="#b02d1c"/><circle cx="-5" cy="-4" r="2.2" fill="#d2503a"/><circle cx="6" cy="2" r="1.8" fill="#d2503a"/><circle cx="-1" cy="7" r="1.6" fill="#7d1c11"/><circle cx="5" cy="-7" r="1.4" fill="#7d1c11"/>')
    if kind == "sausage":
        return blob(9, x, y, rnd, "#6b4226") + blob(4, x - 2, y - 2, rnd, "#855637", 5)
    if kind == "chorizo":
        return blob(6, x, y, rnd, "#7c1f14", 6) + blob(2.5, x + 1, y - 1, rnd, "#a8351f", 5)
    if kind == "bacon":
        return g('<rect x="-15" y="-6" width="30" height="12" rx="4" fill="#b9463a"/><path d="M-12-2h24M-12 2.5h24" stroke="#f0b8a0" stroke-width="2.4" stroke-linecap="round"/>')
    if kind == "mushroom":
        return g('<path d="M-13 2a13 12 0 0 1 26 0c0 3-4 4-7 4h-2v7a4 4 0 0 1-8 0V6h-2c-3 0-7-1-7-4Z" fill="#e9dcc3" stroke="#b9a583" stroke-width="1.6"/><path d="M-8 1a8 7 0 0 1 16 0" fill="none" stroke="#b9a583" stroke-width="1.4"/>')
    if kind == "onion":
        return g('<path d="M-14 0a14 11 0 0 1 28 0" fill="none" stroke="#8e3a7a" stroke-width="4" stroke-linecap="round"/><path d="M-9 1a9 7 0 0 1 18 0" fill="none" stroke="#e6c9dd" stroke-width="2.4" stroke-linecap="round"/>')
    if kind in ("green", "redpep"):
        c = "#3f8a35" if kind == "green" else "#d23a22"
        return g(f'<path d="M-13 4q13-16 26 0" fill="none" stroke="{c}" stroke-width="6.5" stroke-linecap="round"/><path d="M-10 2q10-11 20 0" fill="none" stroke="#ffffff" stroke-opacity=".28" stroke-width="1.6" stroke-linecap="round"/>')
    if kind == "tomato":
        return g('<circle r="13" fill="#c9311f"/><circle r="10" fill="#e25a3c"/><path d="M0-8v16M-7-4l14 8M-7 4l14-8" stroke="#f3a48c" stroke-width="1.6"/><circle r="2.4" fill="#f3d9a0"/>')
    if kind == "olive":
        return g('<circle r="7.5" fill="#241a1c"/><circle r="3" fill="#e8b85a"/>')
    if kind == "chicken":
        return blob(11, x, y, rnd, "#e9cfa0", 6, .22) + blob(5, x + 2, y - 2, rnd, "#f4e3bf", 5, .2)
    if kind == "jalapeno":
        return g('<circle r="9" fill="#2f7a2c"/><circle r="6" fill="#9ccf6a"/><circle cx="-2" cy="-1" r="1.2" fill="#f1ecc9"/><circle cx="2" cy="2" r="1.2" fill="#f1ecc9"/><circle cx="2" cy="-2.5" r="1" fill="#f1ecc9"/>')
    return ""

def scatter(rnd, n, reach, gap, taken):
    out = []
    for _ in range(n * 60):
        if len(out) == n: break
        a, r = rnd.uniform(0, math.tau), reach * math.sqrt(rnd.uniform(0.02, 1))
        x, y = 200 + math.cos(a) * r, 200 + math.sin(a) * r
        if all((x - px) ** 2 + (y - py) ** 2 > (gap + pg) ** 2 / 4 for px, py, pg in taken):
            taken.append((x, y, gap)); out.append((x, y))
    return out

def pizza(seed, toppings, sauce="#b5301f", cheese="#f0c261", drizzle=None, board=True):
    rnd, parts, taken = random.Random(seed), [], []
    if board:
        parts.append('<circle cx="200" cy="200" r="197" fill="#4a2f18"/><circle cx="200" cy="200" r="197" fill="none" stroke="#6b4626" stroke-width="5"/>')
    parts.append('<circle cx="200" cy="200" r="182" fill="#c98a32"/><circle cx="200" cy="200" r="176" fill="#dfa84c"/>')
    for i in range(16):   # the crust, baked unevenly
        a = i / 16 * math.tau + rnd.uniform(-.1, .1)
        parts.append(blob(rnd.uniform(5, 10), 200 + math.cos(a) * 172, 200 + math.sin(a) * 172, rnd, rnd.choice(["#b9772a", "#eab95f", "#a8661f"]), 6, .35))
    parts.append(f'<circle cx="200" cy="200" r="161" fill="{sauce}"/><circle cx="200" cy="200" r="154" fill="{cheese}"/>')
    for _ in range(18):   # the cheese, melted in patches
        a, r = rnd.uniform(0, math.tau), 145 * math.sqrt(rnd.random())
        parts.append(blob(rnd.uniform(10, 24), 200 + math.cos(a) * r, 200 + math.sin(a) * r, rnd, rnd.choice(["#f7d47e", "#e8b04e", "#f3c96b", "#e2a540"]), 7, .4).replace("/>", ' opacity=".75"/>'))
    for kind, n, gap in toppings:
        for x, y in scatter(rnd, n, 132, gap, taken):
            parts.append(top(kind, x, y, rnd))
    if drizzle:
        d = "M70 120" + "".join(f" Q{120 + i * 34 + rnd.uniform(-8, 8):.0f} {60 + (i % 2) * 300 + rnd.uniform(-20, 20):.0f} {105 + i * 36:.0f} {(300 if i % 2 == 0 else 100) + rnd.uniform(-15, 15):.0f}" for i in range(7))
        parts.append(f'<path d="{d}" fill="none" stroke="{drizzle}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" opacity=".92"/>')
    cuts = "".join(f'<path d="M200 200L{200 + math.cos(i * math.pi / 4 + .39) * 180:.1f} {200 + math.sin(i * math.pi / 4 + .39) * 180:.1f}"/>' for i in range(8))
    parts.append(f'<g stroke="#9a6a22" stroke-width="2.2" opacity=".55">{cuts}</g>')
    return "".join(parts)

def wings(seed):
    rnd, parts = random.Random(seed), ['<rect x="26" y="40" width="348" height="320" rx="38" fill="#3b2415"/><rect x="40" y="54" width="320" height="292" rx="28" fill="#f4ead6"/>']
    for i in range(9):  # the paper, checked like a ballpark basket
        parts.append(f'<path d="M{40 + i * 40} 54v292M40 {54 + i * 36.5:.0f}h320" stroke="#c8201a" stroke-width="2" opacity=".2"/>')
    for (x, y, a) in [(120, 130, -30), (200, 110, 15), (275, 150, 60), (105, 215, 20), (190, 200, -50), (265, 235, -15), (150, 285, 40), (235, 300, 5)]:
        parts.append(f'<g transform="translate({x} {y}) rotate({a + rnd.uniform(-8, 8):.0f})"><path d="M-46 0c0-20 20-28 40-24s40 8 46 20-4 22-22 24-64 6-64-20Z" fill="#b5551d"/><path d="M-40-2c2-14 18-19 34-16s32 6 38 14" fill="none" stroke="#e08a3c" stroke-width="5" stroke-linecap="round"/><circle cx="-18" cy="8" r="2.5" fill="#7a3210"/><circle cx="8" cy="10" r="2" fill="#7a3210"/><circle cx="20" cy="0" r="2" fill="#f0a858"/></g>')
    parts.append('<circle cx="318" cy="308" r="40" fill="#e6dcc6"/><circle cx="318" cy="308" r="33" fill="#fbf8f2"/><circle cx="308" cy="300" r="2" fill="#7fa23f"/><circle cx="326" cy="314" r="2" fill="#7fa23f"/><circle cx="320" cy="296" r="1.6" fill="#7fa23f"/>')
    parts.append('<g stroke-linecap="round"><path d="M58 318l56-22" stroke="#7fa23f" stroke-width="11"/><path d="M62 334l58-14" stroke="#9cc25a" stroke-width="11"/></g>')
    return "".join(parts)

DISHES = {
    "Grand Slam": pizza(11, [("pepperoni", 9, 44), ("bacon", 6, 36), ("sausage", 10, 26), ("chorizo", 14, 18)]),
    "Bases Loaded": pizza(22, [("pepperoni", 7, 44), ("mushroom", 6, 36), ("onion", 6, 34), ("green", 5, 32), ("redpep", 4, 32), ("sausage", 8, 24)]),
    "Going Yard": pizza(33, [("tomato", 6, 38), ("mushroom", 6, 36), ("onion", 6, 34), ("green", 6, 32), ("redpep", 5, 32), ("olive", 12, 20)]),
    "Barn Burner": pizza(44, [("chicken", 9, 34), ("jalapeno", 9, 26), ("onion", 6, 34), ("chorizo", 14, 18)], sauce="#c7501c", cheese="#f2b85a", drizzle="#d9491c"),
    "Fowl Ball": pizza(55, [("chicken", 11, 34), ("onion", 9, 34)], sauce="#5e2a17", cheese="#f0c261", drizzle="#4a1f12"),
    "one pound of wings": wings(66),
}
HERO = pizza(7, [("pepperoni", 9, 46), ("mushroom", 6, 36), ("onion", 6, 34), ("green", 6, 32), ("redpep", 4, 32), ("sausage", 10, 24), ("olive", 6, 20)])

def main():
    p = pathlib.Path(__file__).parent.parent / "site" / "index.html"
    h = p.read_text(encoding="utf-8")
    for key, art in DISHES.items():
        pat = re.compile(r'<figure class="(?:slot|dish)[^"]*" role="img" aria-label="(Photo placeholder: ' + re.escape(key) + r'[^"]*)">.*?</figure>', re.S)
        m = pat.search(h); assert m, key
        note = re.search(r'<span class="slot__what">(.*?)</span><span class="slot__size">(.*?)</span>', m.group(0), re.S)
        what, size = note.group(1), note.group(2)
        tone = {"Grand Slam": "navy", "Bases Loaded": "red", "Going Yard": "cream", "Barn Burner": "red", "Fowl Ball": "navy", "one pound of wings": "cream"}[key]
        fig = (f'<figure class="dish dish--{tone}" role="img" aria-label="{m.group(1)}">\n          <svg viewBox="0 0 400 400" class="dish__art" aria-hidden="true">{art}</svg>\n'
               f'          <span class="slot__tag">Photo slot</span><span class="dish__note"><span class="slot__what">{what}</span><span class="slot__size">{size}</span></span>\n        </figure>')
        h = h[:m.start()] + fig + h[m.end():]
    # the hero pizza: one slice is its own group, so it can be pulled out
    wedge = "M200 200L366.4 268.9A180 180 0 0 1 268.9 366.4Z"
    hero = (f'<svg viewBox="-30 -30 460 460" class="plate__art" role="img" aria-label="Illustrated pizza standing in for the hero photo">'
            f'<defs><clipPath id="cut-rest"><path clip-rule="evenodd" d="M-30-30h460v460h-460Z{wedge}"/></clipPath><clipPath id="cut-slice"><path d="{wedge}"/></clipPath></defs>'
            f'<circle cx="200" cy="200" r="197" fill="#4a2f18"/><circle cx="200" cy="200" r="197" fill="none" stroke="#6b4626" stroke-width="5"/>'
            f'<g clip-path="url(#cut-rest)">{pizza(7, [("pepperoni", 9, 46), ("mushroom", 6, 36), ("onion", 6, 34), ("green", 6, 32), ("redpep", 4, 32), ("sausage", 10, 24), ("olive", 6, 20)], board=False)}</g>'
            f'<g class="plate__slice"><g clip-path="url(#cut-slice)">{pizza(7, [("pepperoni", 9, 46), ("mushroom", 6, 36), ("onion", 6, 34), ("green", 6, 32), ("redpep", 4, 32), ("sausage", 10, 24), ("olive", 6, 20)], board=False)}</g></g></svg>')
    pat = re.compile(r'<svg viewBox="[^"]*" class="plate__art".*?</svg>', re.S)
    assert pat.search(h); h = pat.sub(lambda _: hero, h, count=1)
    p.write_text(h, encoding="utf-8", newline="")
    print("dishes drawn:", len(DISHES) + 1, "| page size KB:", round(len(h.encode()) / 1024))

main()
