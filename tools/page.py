"""Writes site/index.html. Run after changing copy here: python tools/page.py"""
import pathlib, re, json, html as _h
ROOT = pathlib.Path(__file__).resolve().parents[1]
old = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
SPRITE = re.search(r'<svg width="0" height="0" class="sprite".*?</svg>', old, re.S).group(0)
if "i-plus" not in SPRITE:
    SPRITE = SPRITE.replace("</svg>", '  <symbol id="i-plus" viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></symbol>\n  <symbol id="i-beer" viewBox="0 0 24 24"><path d="M6 8h10v11a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V8ZM16 11h2a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2h-2M6 8a3 3 0 0 1 3-4 3.500 3.500 0 0 1 6 0 2.500 2.500 0 0 1 1 4M9.500 12v5M12.500 12v5"/></symbol>\n</svg>')
if "i-minus" not in SPRITE:
    SPRITE = SPRITE.replace("</svg>", '  <symbol id="i-minus" viewBox="0 0 24 24"><path d="M5 12h14"/></symbol>\n  <symbol id="i-cart" viewBox="0 0 24 24"><path d="M3 4h2.500l2.200 10.500h10.300l2-7.500H7"/><circle cx="9.500" cy="19" r="1.400"/><circle cx="17" cy="19" r="1.400"/></symbol>\n  <symbol id="i-trash" viewBox="0 0 24 24"><path d="M4 7h16M9 7V4.500h6V7M6.500 7l1 12.500h9l1-12.500M10 11v5M14 11v5"/></symbol>\n</svg>')
BALL = re.search(r'<svg class="brand__ball".*?</svg>', old, re.S).group(0)
ORDER = "order.html"; REAL_ORDER = "https://grandslamvista.com/order/"; SITE = "https://grandslamvista.com"
MAPS = "https://www.google.com/maps/dir/?api=1&amp;destination=Grand+Slam+Pizza%2C+1910+Shadowridge+Dr+%23101%2C+Vista%2C+CA+92081"
REVIEWS = "https://www.google.com/maps/search/?api=1&amp;query=Grand+Slam+Pizza%2C+1910+Shadowridge+Dr+%23101%2C+Vista%2C+CA+92081"
def i(n, c="i"): return f'<svg class="{c}" aria-hidden="true"><use href="#i-{n}"/></svg>'
def pic(name, widths, w, h, alt, sizes, lazy=True, cls=""):
    a = ", ".join(f"img/{name}-{x}.avif {x}w" for x in widths); b = ", ".join(f"img/{name}-{x}.webp {x}w" for x in widths)
    load = 'loading="lazy" decoding="async"' if lazy else 'fetchpriority="high" decoding="async"'
    return f'<picture><source type="image/avif" srcset="{a}" sizes="{sizes}"><img{" class=" + chr(34) + cls + chr(34) if cls else ""} src="img/{name}-{widths[-1]}.webp" srcset="{b}" sizes="{sizes}" width="{w}" height="{h}" alt="{alt}" {load}></picture>'
PIES = [
 ("grand-slam", "pie-grand-slam", "Grand Slam", "Pepperoni, sausage, Canadian bacon and chorizo on house red sauce. The meat lover's pick.", "from <b>$16.99</b>", "Meat lover's", "tag--red", "A meat lover's pizza seen from above"),
 ("bases-loaded", "pie-bases-loaded", "Bases Loaded", "Pepperoni, sausage, Canadian bacon, mushroom, red onion and bell peppers. The full combo.", "from <b>$16.99</b>", "Combo", "", "A combo pizza with olives and pepperoni being cut on a plate"),
 ("going-yard", "pie-going-yard", "Going Yard", "Mushrooms, red onion, garlic, bell peppers, tomato and black olive. Crisp and fresh.", "from <b>$16.99</b>", "Vegetarian", "tag--green", "A vegetable pizza with tomato and olives in its box"),
 ("barn-burner", "pie-barn-burner", "Barn Burner", "Buffalo sauce, chicken, jalape&ntilde;os, chorizo and red onion, finished with a buffalo drizzle.", "from <b>$16.99</b>", "Spicy", "tag--red", "Close view of a pizza with jalape&ntilde;os and melted cheese"),
 ("fowl-ball", "pie-fowl-ball", "Fowl Ball", "BBQ sauce base, chicken, red onion and mozzarella with a BBQ drizzle on top.", "from <b>$16.99</b>", "BBQ chicken", "", "A chicken pizza seen from above"),
 ("wings", "wings", "Wings by the Pound", "Oven roasted plain or buffalo dry rub, with one dipping sauce. Built for sharing.", "<b>$10.99</b>", "Side", "", "Chicken wings cooking in a pan"),
]
cards = "\n".join(f'''      <li class="card reveal" id="{pid}">
        <figure class="shot">{pic(img, (420, 800), 800, 600, alt, "(min-width: 1024px) 380px, (min-width: 768px) 46vw, 78vw")}</figure>
        <div class="card__body">
          <span class="card__no" aria-hidden="true">{n}</span>
          <h3>{name}</h3>
          <p>{desc}</p>
          <p class="card__foot"><span class="price">{price}</span><span class="tag {tcls}">{tag}</span></p>
          <p class="card__act"><a class="btn btn--navy card__add" href="{ORDER}" data-add="{pid}">{i("plus")}Add<span class="sr"> {name} to cart</span></a>{"" if pid == "wings" else f'<a class="card__go" href="#ondeck" data-detail="{pid}">View in 3D<span class="sr">: {name}</span>' + i("arrow") + "</a>"}</p>
        </div>
      </li>''' for n, (pid, img, name, desc, price, tag, tcls, alt) in enumerate(PIES, 1))
DEALS = [("For two", "", "Double Play", "Small 2-topping pizza, 6 wings or 4 tenders, and 2 pints of select draft beer.", "29"), ("Family", "", "The 4-Bagger", "Medium 2-topping pizza, small garden salad, 4-piece garlic bread and 1 lb of spaghetti.", "39"),
         ("Kickoff", "hot", "Game Day", "Large 2-topping pizza, 8 wings or 6 tenders, and a pitcher of select draft beer.", "49"), ("The crew", "", "Watch Party Pack", "Two large 2-topping pizzas, large garden salad, and 12 wings or 8 tenders.", "69")]
tickets = "\n".join(f'''      <li class="ticket{" ticket--hot" if hot else ""} reveal">
        <div class="ticket__main"><p class="ticket__for">{who}</p><h3>{name}</h3><p>{what}</p></div>
        <div class="ticket__stub"><span class="ticket__price"><sup>$</sup>{p}<sup>.99</sup></span><a class="ticket__go" href="{ORDER}" data-add="deal-{p}">Add<span class="sr"> {name} to cart</span></a></div>
      </li>''' for who, hot, name, what, p in DEALS)
SIZES = [("Small", "10 in", 16.99), ("Medium", "12 in", 20.99), ("Large", "14 in", 24.99), ("X-Large", "16 in", 28.99)]
PIE3D = {"grand-slam": (["pepperoni", "sausage", "bacon"], ["Pepperoni", "Sausage", "Canadian bacon", "Chorizo", "House red sauce"]),
         "bases-loaded": (["pepperoni", "sausage", "bacon", "mushroom", "onion", "pepper"], ["Pepperoni", "Sausage", "Canadian bacon", "Mushroom", "Red onion", "Bell peppers"]),
         "going-yard": (["mushroom", "onion", "pepper", "olive"], ["Mushrooms", "Red onion", "Garlic", "Bell peppers", "Tomato", "Black olive"]),
         "barn-burner": (["chicken", "jalapeno", "sausage", "onion"], ["Buffalo sauce", "Chicken", "Jalape\u00f1os", "Chorizo", "Red onion", "Buffalo drizzle"]),
         "fowl-ball": (["chicken", "onion"], ["BBQ sauce base", "Chicken", "Red onion", "Mozzarella", "BBQ drizzle"])}
DATA = {"sizes": [{"name": a, "inch": b, "price": c} for a, b, c in SIZES], "items": {}, "base": 17.99, "each": 2}
for n, (pid, img, name, desc, price, tag, tcls, alt) in enumerate(PIES, 1):
    it = {"no": n, "name": name, "desc": _h.unescape(desc), "tag": tag, "tcls": tcls, "img": img}
    if pid in PIE3D: it["tops"], it["on"] = PIE3D[pid]
    else: it["price"] = 10.99
    DATA["items"][pid] = it
for who, hot, name, what, p in DEALS: DATA["items"]["deal-" + p] = {"name": name, "note": "Game-day deal", "price": float(p) + .99}
DATA["topNames"] = {"pepperoni": "Pepperoni", "sausage": "Sausage", "mushroom": "Mushrooms", "pepper": "Bell peppers", "olive": "Black olives", "onion": "Red onion", "jalapeno": "Jalape\u00f1os"}
picks = "\n".join(f'          <button type="button" class="pick" data-pick="{pid}" aria-pressed="{"true" if k == 0 else "false"}"><b aria-hidden="true">{k + 1}</b>{PIES[k][2]}</button>' for k, pid in enumerate(PIE3D))
sizes = "\n".join(f'          <label class="size"><input type="radio" name="size" value="{k}"{" checked" if k == 2 else ""}><span><b>{a}</b><small>{b}</small><em>${c:.2f}</em></span></label>' for k, (a, b, c) in enumerate(SIZES))
onlist = "".join(f"<li>{x}</li>" for x in PIE3D["grand-slam"][1])
TOPS = [("pepperoni", "Pepperoni"), ("sausage", "Sausage"), ("mushroom", "Mushrooms"), ("pepper", "Bell peppers"), ("olive", "Black olives"), ("onion", "Red onion"), ("jalapeno", "Jalape&ntilde;os")]
chips = "\n".join(f'          <button type="button" class="top" data-top="{k}" aria-pressed="{"true" if k == "pepperoni" else "false"}"><span class="top__dot top__dot--{k}" aria-hidden="true"></span>{n}<span class="top__plus" aria-hidden="true">{i("plus")}</span></button>' for k, n in TOPS)
HOURS = [(1, "Mon", "11:00 am to 8:00 pm"), (2, "Tue", "11:00 am to 8:00 pm"), (3, "Wed", "11:00 am to 8:00 pm"), (4, "Thu", "11:00 am to 8:00 pm"), (5, "Fri", "11:00 am to 9:00 pm"), (6, "Sat", "11:00 am to 9:00 pm"), (0, "Sun", "11:00 am to 8:00 pm")]
hours = "\n".join(f'          <tr data-day="{d}"><th scope="row">{n}</th><td>{t}</td></tr>' for d, n, t in HOURS)
SCHEMA = {"@context": "https://schema.org", "@type": "Restaurant", "name": "Grand Slam Pizza", "servesCuisine": ["Pizza", "Chicago tavern style pizza", "Wings"], "priceRange": "$$",
  "address": {"@type": "PostalAddress", "streetAddress": "1910 Shadowridge Dr #101", "addressLocality": "Vista", "addressRegion": "CA", "postalCode": "92081", "addressCountry": "US"},
  "acceptsReservations": False, "potentialAction": {"@type": "OrderAction", "target": "https://grandslam-concept.greatodeal.tech/order.html", "deliveryMethod": ["http://purl.org/goodrelations/v1#DeliveryModePickUp", "http://purl.org/goodrelations/v1#DeliveryModeOwnFleet"]},
  "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Sunday"], "opens": "11:00", "closes": "20:00"}, {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Friday", "Saturday"], "opens": "11:00", "closes": "21:00"}]}
ticker = "".join(f"<span>{t}</span>" for t in ["Hit a grand slam with every bite", "Chicago tavern style", "Handcrafted to order", "So good it's going, going, gone", "Cold draft beer"] * 2)
html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Grand Slam Pizza | Chicago Tavern Style Pizza in Vista, CA</title>
<meta name="description" content="Chicago tavern style pizza, wings and cold draft beer at 1910 Shadowridge Dr in Vista, CA. Order online for pickup or delivery, build your own pizza, or join rewards for a free medium pizza.">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#0B1F3A">
<meta property="og:type" content="restaurant">
<meta property="og:title" content="Grand Slam Pizza | Chicago Tavern Style Pizza in Vista, CA">
<meta property="og:description" content="Loaded pizzas, wings and cold draft beer in Vista. Order online for pickup or delivery.">
<meta property="og:image" content="img/pie-grand-slam-800.webp">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="fonts/alfa-slab-one-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/barlow-condensed-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" as="image" type="image/avif" imagesrcset="img/stadium-tall-480.avif 480w, img/stadium-tall-820.avif 820w" imagesizes="100vw" media="(max-width: 759px)">
<link rel="preload" as="image" type="image/avif" imagesrcset="img/stadium-720.avif 720w, img/stadium-1440.avif 1440w" imagesizes="100vw" media="(min-width: 760px)">
<link rel="stylesheet" href="styles.css?v=5">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230B1F3A'/%3E%3Ccircle cx='16' cy='16' r='9' fill='%23F3EEE4'/%3E%3Cpath d='M10 10c3 3 3 9 0 12M22 10c-3 3-3 9 0 12' fill='none' stroke='%23C8201A' stroke-width='1.6'/%3E%3C/svg%3E">
<script>/* decide before first paint whether this visitor gets the 3D pie or the still picture, so nothing jumps later */
(function(){{try{{var d=document.documentElement,gl=!!window.WebGL2RenderingContext,n=navigator,
low=(n.deviceMemory&&n.deviceMemory<=2)||(n.hardwareConcurrency&&n.hardwareConcurrency<=2)||(n.connection&&n.connection.saveData);
d.className+=" js"+(gl&&!low&&!matchMedia("(prefers-reduced-motion: reduce)").matches&&!/[?&]still\\b/.test(location.search)?" want3d":" still");}}catch(e){{document.documentElement.className+=" js still";}}}})();</script>
<script type="application/ld+json">{json.dumps(SCHEMA, separators=(",", ":"))}</script>
</head>
<body data-phone="" data-order="{ORDER}">
<a class="skip" href="#main">Skip to content</a>
<div class="progress" id="progress" aria-hidden="true"></div>

<!-- Icons: one set, 24 box, 1.75 stroke -->
{SPRITE}

<div class="strip">
  <div class="wrap strip__in">
    <p class="strip__open"><span class="dot" id="openDot" aria-hidden="true"></span><span id="openText">Open daily from 11:00 am</span></p>
    <p class="strip__offer"><a href="#rewards">Join rewards, get a free medium pizza{i("arrow")}</a></p>
  </div>
</div>

<header class="head" id="top">
  <div class="wrap head__in">
    <a class="brand" href="#top">
      {BALL}
      <span class="brand__name">Grand Slam<span>Pizza &middot; Vista, CA</span><span class="sr">, home</span></span>
    </a>
    <nav class="nav" id="nav" aria-label="Main">
      <a href="#lineup">Menu</a>
      <a href="#build">Build a pizza</a>
      <a href="#deals">Deals</a>
      <a href="#rewards">Rewards</a>
      <a href="#visit">Visit</a>
    </nav>
    <div class="head__act">
      <a class="btn btn--ghost head__call" data-call hidden href="#visit">{i("phone")}<span>Call to order</span></a>
      <a class="btn btn--red" href="{ORDER}">{i("bag")}Order Online</a>
      <button class="cartbtn" type="button" data-cart-open aria-label="Open cart">{i("cart")}<span class="cartbtn__n" data-cart-count hidden>0</span></button>
      <button class="burger" id="burger" aria-expanded="false" aria-controls="nav" aria-label="Open menu">{i("menu")}</button>
    </div>
  </div>
</header>

<main id="main">

<!-- THE PITCH: hero and scroll story share one pinned stage -->
<section class="stage" id="stage" aria-labelledby="hero-h">
  <div class="stage__pin" aria-hidden="true">
    <div class="stage__bg"><picture>
      <source media="(max-width: 759px)" type="image/avif" srcset="img/stadium-tall-480.avif 480w, img/stadium-tall-820.avif 820w" sizes="100vw">
      <source media="(max-width: 759px)" srcset="img/stadium-tall-480.webp 480w, img/stadium-tall-820.webp 820w" sizes="100vw">
      <source type="image/avif" srcset="img/stadium-720.avif 720w, img/stadium-1440.avif 1440w" sizes="100vw">
      <img src="img/stadium-1440.webp" srcset="img/stadium-720.webp 720w, img/stadium-1440.webp 1440w" sizes="100vw" width="1440" height="900" alt="" fetchpriority="high" decoding="async">
    </picture></div>
    <div class="stage__beam"></div>
    <picture class="stage__still"><img src="img/pie-still-1100.webp" srcset="img/pie-still-560.webp 560w, img/pie-still-1100.webp 1100w" sizes="(max-width: 759px) 118vw, 56vw" width="1100" height="800" alt="" decoding="async"></picture>
    <div class="stage__gl" id="gl"></div>
  </div>

  <div class="stage__flow">
    <div class="pitch">
      <div class="wrap">
        <div class="pitch__copy">
          <p class="kicker"><span class="kicker__no">Vista, CA</span>So good it's going, going, gone</p>
          <h1 id="hero-h"><span class="ln"><span>Hit a</span></span><span class="ln"><span><em>grand slam</em></span></span><span class="ln"><span>with every bite.</span></span></h1>
          <p class="hero__lead">Chicago tavern style pizza, handcrafted to order and loaded to the edge. Pick it up, get it delivered, or bring the whole team in.</p>
          <div class="hero__cta">
            <a class="btn btn--red btn--lg" href="{ORDER}">{i("bag")}Order Online</a>
            <a class="btn btn--line btn--lg" href="#lineup">View Menu</a>
          </div>
          <ul class="hero__proof" aria-label="Good to know">
            <li>{i("gift")}<span><b>Free medium pizza</b> when you join rewards</span></li>
            <li>{i("star")}<span><a href="{REVIEWS}" rel="noopener">Read our reviews on Google</a></span></li>
          </ul>
        </div>
      </div>
      <p class="scrollcue" aria-hidden="true"><span></span>Scroll for the replay</p>
    </div>

    <div class="beats">
      <article class="beat beat--right">
        <div class="beat__card">
          <p class="beat__no">2nd inning</p>
          <h2>The pull</h2>
          <p>Handcrafted to order, baked until the cheese lets go like this. Every slice, every time.</p>
        </div>
      </article>
      <article class="beat beat--left">
        <div class="beat__card">
          <p class="beat__no">3rd inning</p>
          <h2>Loaded to the edge</h2>
          <p>Keep scrolling and the toppings come in. Tap one to jump to its pizza.</p>
          <ul class="drops" id="drops">
            <li><a href="#bases-loaded" data-step="0"><span class="top__dot top__dot--mushroom" aria-hidden="true"></span>Mushrooms and peppers<b>Bases Loaded</b></a></li>
            <li><a href="#grand-slam" data-step="1"><span class="top__dot top__dot--sausage" aria-hidden="true"></span>Sausage<b>Grand Slam</b></a></li>
            <li><a href="#going-yard" data-step="2"><span class="top__dot top__dot--olive" aria-hidden="true"></span>Olives and red onion<b>Going Yard</b></a></li>
            <li><a href="#barn-burner" data-step="3"><span class="top__dot top__dot--jalapeno" aria-hidden="true"></span>Jalape&ntilde;os<b>Barn Burner</b></a></li>
          </ul>
        </div>
      </article>
    </div>
  </div>
</section>

<div class="waysbar"><div class="wrap">
  <ul class="ways" aria-label="Ways to order">
    <li><a href="{ORDER}">{i("bag")}<span><b>Pickup</b>Order ahead, skip the line</span></a></li>
    <li><a href="{ORDER}">{i("truck")}<span><b>Delivery</b>Brought to your door</span></a></li>
    <li><a href="#visit">{i("table")}<span><b>Dine in</b>Cold draft beer on tap</span></a></li>
  </ul>
</div></div>

<div class="ticker" aria-hidden="true"><div class="ticker__run">{ticker}</div></div>

<!-- THE LINEUP -->
<section class="sec lineup" id="lineup" aria-labelledby="lineup-h">
  <div class="wrap">
    <header class="sec__head">
      <p class="eyebrow">The Lineup</p>
      <h2 id="lineup-h">Something for every&nbsp;fan</h2>
      <p class="sec__sub">Our specialty pizzas, in batting order. <span class="swipehint">Swipe to see them all.</span></p>
    </header>
    <ol class="cards">
{cards}
    </ol>
    <p class="sec__more"><a class="btn btn--navy" href="{ORDER}">Order from the menu{i("arrow")}</a><span class="fine">Sample prices. Photos are stand-ins until the restaurant's own are shot.</span></p>
  </div>
</section>

<!-- NOW BATTING: pick a pizza, turn it in 3D, choose a size, add it -->
<section class="deck" id="ondeck" aria-labelledby="deck-h">
  <div class="wrap deck__in">
    <div class="deck__stage" id="deckStage">
      <span class="deck__num" id="deckNum" aria-hidden="true">1</span>
      <picture class="deck__still"><img id="deckImg" src="img/pie-grand-slam-800.webp" width="800" height="600" alt="" loading="lazy" decoding="async"></picture>
      <div class="deck__gl" id="glDeck" aria-hidden="true"></div>
      <div class="views" id="views" role="group" aria-label="3D view" hidden>
        <button type="button" data-view="angle" aria-pressed="true">Angle</button>
        <button type="button" data-view="top" aria-pressed="false">Top</button>
        <button type="button" data-view="close" aria-pressed="false">Close up</button>
      </div>
      <p class="deck__hint" id="deckHint" hidden>Drag to turn</p>
    </div>
    <div class="deck__panel">
      <p class="eyebrow">Now batting</p>
      <div class="picks" role="group" aria-label="Choose a pizza">
{picks}
      </div>
      <h2 id="deck-h" aria-live="polite"><span id="deckName">Grand Slam</span></h2>
      <p class="deck__meta"><span class="tag tag--red" id="deckTag">Meat lover's</span></p>
      <p class="deck__desc" id="deckDesc">{PIES[0][3]}</p>
      <ul class="deck__on" id="deckOn" aria-label="On this pizza">{onlist}</ul>
      <fieldset class="sizes">
        <legend>Choose a size</legend>
        <div class="sizes__row">
{sizes}
        </div>
      </fieldset>
      <div class="deck__buy">
        <div class="qty" role="group" aria-label="How many">
          <button type="button" data-qty="-1" aria-label="One less">{i("minus")}</button>
          <output id="deckQty" aria-live="polite">1</output>
          <button type="button" data-qty="1" aria-label="One more">{i("plus")}</button>
        </div>
        <a class="btn btn--red btn--lg deck__add" id="deckAdd" href="{ORDER}">{i("cart")}Add to cart<b id="deckPrice">$24.99</b></a>
      </div>
      <p class="fine">Sample prices. The 3D pizza shows the main toppings, not every one.</p>
    </div>
  </div>
</section>

<!-- BUILD YOUR PIZZA -->
<section class="sec build" id="build" aria-labelledby="build-h">
  <div class="wrap build__in">
    <div class="build__stage">
      <picture class="build__still"><img src="img/pie-top-900.webp" srcset="img/pie-top-520.webp 520w, img/pie-top-900.webp 900w" sizes="(max-width: 899px) 92vw, 46vw" width="900" height="900" alt="A cheese and pepperoni pizza on a wooden board" loading="lazy" decoding="async"></picture>
      <div class="build__gl" id="glBuild" aria-hidden="true"></div>
    </div>
    <div class="build__panel">
      <p class="eyebrow">Create your own</p>
      <h2 id="build-h">Build your pizza</h2>
      <p class="sec__sub">Tap a topping and watch it land. Tap again to take it off.</p>
      <div class="tops" role="group" aria-label="Toppings">
{chips}
      </div>
      <div class="bill" aria-live="polite">
        <p class="bill__line"><span>Large cheese pizza</span><span>$17.99</span></p>
        <p class="bill__line"><span id="billTops">1 topping</span><span id="billTopsPrice">$2.00</span></p>
        <p class="bill__total"><span>Your pizza</span><b id="billTotal">$19.99</b></p>
      </div>
      <a class="btn btn--red btn--lg build__go" id="buildAdd" href="{ORDER}">{i("cart")}Add to cart</a>
      <a class="build__now" href="{ORDER}" data-now>Or order this pizza now{i("arrow")}</a>
      <p class="fine">Sample prices. You pick the same toppings on the order page.</p>
    </div>
  </div>
</section>

<!-- DEALS -->
<section class="sec deals" id="deals" aria-labelledby="deals-h">
  <div class="wrap">
    <header class="sec__head sec__head--light">
      <p class="eyebrow">Game-Day Deals</p>
      <h2 id="deals-h">Pick your ticket</h2>
      <p class="sec__sub">Four bundles, for two people up to the whole crew.</p>
    </header>
    <ul class="tickets" aria-label="Meal deals">
{tickets}
    </ul>
    <p class="fine fine--light">Sample prices. Beer for guests 21 and over.</p>
  </div>
</section>

<!-- REWARDS -->
<section class="sec rewards" id="rewards" aria-labelledby="rewards-h">
  <div class="wrap rewards__in">
    <div class="rewards__copy">
      <p class="eyebrow">Grand Slam Rewards</p>
      <h2 id="rewards-h">Sign up and score&nbsp;big</h2>
      <p class="sec__sub">Join today and your first medium pizza is on us. No questions asked.</p>
      <ol class="bases">
        <li><b>Eat pizza</b></li><li><b>Earn points</b></li><li><b>Get rewards</b></li>
      </ol>
      <!-- DerbyFlow plugs in here: swap the action for the DerbyFlow sign-up endpoint, keep the field name -->
      <form class="join" id="join" action="#rewards" method="post" data-derbyflow="rewards-signup" data-derbyflow-location="vista" novalidate>
        <label for="join-phone">Mobile number</label>
        <div class="join__row">
          <input id="join-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="Your mobile number" required aria-describedby="join-help">
          <button class="btn btn--red" type="submit">Join free</button>
        </div>
        <p class="join__help" id="join-help">Free to join. This concept form does not send your number anywhere.</p>
        <p class="join__done" id="join-done" role="status" hidden></p>
      </form>
    </div>
    <div class="catch" id="catch" aria-hidden="true">
      <svg viewBox="0 0 420 320" class="catch__art">
        <path class="catch__arc" d="M20 250 C 110 20, 250 10, 318 150" fill="none" stroke="#0B1F3A" stroke-width="2" stroke-dasharray="3 9" stroke-linecap="round" opacity=".35"/>
        <g class="catch__glove">
          <path d="M262 232c-18-22-22-58-10-84 4-10 16-10 20 0l6 18 2-52c0-14 20-14 22 0l2 44 6-56c2-14 22-12 22 2l-2 58 10-46c4-13 22-9 20 5l-10 62c14-14 30-22 38-12 6 8-4 18-14 28-16 16-22 40-44 56-24 16-52 6-70-23Z" fill="#8A4B1F"/>
          <path d="M270 160c8 20 10 44 4 64M304 164l-4 52M330 168l-10 50M354 178l-18 44" fill="none" stroke="#5E2F10" stroke-width="3" stroke-linecap="round"/>
          <path d="M268 236c20 18 52 22 78 2" fill="none" stroke="#F3EEE4" stroke-width="3" stroke-dasharray="2 8" stroke-linecap="round"/>
          <ellipse cx="312" cy="212" rx="30" ry="24" fill="#6B3614"/>
        </g>
        <g class="catch__ball"><circle r="17" fill="#FBF8F2" stroke="#0B1F3A" stroke-width="1.5"/><path d="M-9 -13c6 8 6 18 0 26M9 -13c-6 8-6 18 0 26" fill="none" stroke="#C8201A" stroke-width="1.6"/></g>
      </svg>
      <p class="catch__prize"><span>Caught it</span>Free medium pizza</p>
    </div>
  </div>
</section>

<!-- BENCHWARMERS -->
<section class="club" aria-labelledby="club-h">
  <div class="club__bg">{pic("taps", (640, 1024), 1024, 576, "", "100vw")}</div>
  <div class="wrap club__in">
    <p class="eyebrow">Benchwarmers Beer Club</p>
    <h2 id="club-h">A cold one, every week, all&nbsp;year</h2>
    <ul class="perks perks--club">
      <li>{i("beer")}<span>One free 22oz beer every week for a full year</span></li>
      <li>{i("check")}<span>A 22oz pour for the price of a 16oz</span></li>
      <li>{i("check")}<span>The official Benchwarmers Club T-shirt</span></li>
      <li>{i("check")}<span>Member events, deals and perks all year</span></li>
    </ul>
    <form class="join join--dark" data-demo data-done="You are on the Benchwarmers list. On the live site the club team would text you the next step." novalidate>
      <label for="club-phone">Join the club: mobile number</label>
      <div class="join__row">
        <input id="club-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="Your mobile number" required>
        <button class="btn btn--red" type="submit">Join the club</button>
      </div>
      <p class="join__done" role="status" hidden></p>
    </form>
    <p class="fine fine--light">For guests 21 and over. This concept form does not send your number anywhere.</p>
  </div>
</section>

<!-- VISIT -->
<section class="sec visit" id="visit" aria-labelledby="visit-h">
  <div class="wrap visit__in">
    <div class="visit__info">
      <p class="eyebrow">Find us</p>
      <h2 id="visit-h">Come by the&nbsp;ballpark</h2>
      <address class="addr">
        {i("pin")}
        <span>Grand Slam Pizza<br>1910 Shadowridge Dr #101<br>Vista, CA 92081</span>
      </address>
      <div class="visit__btns">
        <a class="btn btn--navy" href="{MAPS}" rel="noopener">{i("pin")}Get directions</a>
        <a class="btn btn--line-dark" data-call hidden href="#visit">{i("phone")}Call to order</a>
        <a class="btn btn--line-dark" href="{REVIEWS}" rel="noopener">{i("star")}Reviews</a>
      </div>
    </div>
    <div class="board">
      <p class="board__now"><span class="dot" id="openDot2" aria-hidden="true"></span><span id="openBig">Open daily from 11:00 am</span></p>
      <table class="hours" aria-label="Opening hours">
        <caption>{i("clock")}Hours</caption>
        <tbody>
{hours}
        </tbody>
      </table>
    </div>
  </div>
</section>

<!-- CATERING -->
<section class="sec catering" id="catering" aria-labelledby="catering-h">
  <div class="wrap catering__in">
    <figure class="shot shot--tall reveal">{pic("catering", (480, 800), 800, 1000, "A large loaded pizza in an open box, ready to go", "(min-width: 768px) 40vw, 92vw")}</figure>
    <div class="catering__copy">
      <p class="eyebrow">Catering and fundraisers</p>
      <h2 id="catering-h">Feeding the whole&nbsp;team?</h2>
      <p class="sec__sub">Office lunches, team parties and fundraisers. Tell us the head count and we will send a quote.</p>
      <ul class="perks perks--row">
        <li>{i("users")}<span>Any size group</span></li>
        <li>{i("check")}<span>Pizza, wings and salads</span></li>
        <li>{i("gift")}<span>Fundraiser nights</span></li>
      </ul>
      <form class="join join--quote" data-demo data-done="Thanks. On the live site the catering team would call you back with a quote." novalidate>
        <div class="join__two">
          <div><label for="cat-heads">How many people</label><input id="cat-heads" name="heads" type="number" inputmode="numeric" min="5" placeholder="For example 25"></div>
          <div><label for="cat-phone">Mobile number</label><input id="cat-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="Your mobile number" required></div>
        </div>
        <button class="btn btn--red" type="submit">Request a catering quote</button>
        <p class="join__done" role="status" hidden></p>
        <p class="join__help">This concept form does not send anything.</p>
      </form>
    </div>
  </div>
</section>

</main>

<footer class="foot">
  <div class="wrap foot__in">
    <div class="foot__brand">
      <p class="foot__name">Grand Slam Pizza</p>
      <p>1910 Shadowridge Dr #101<br>Vista, CA 92081</p>
    </div>
    <nav class="foot__nav" aria-label="Footer">
      <a href="#lineup">Menu</a><a href="#build">Build a pizza</a><a href="#deals">Deals</a><a href="#rewards">Rewards</a><a href="#catering">Catering</a><a href="#visit">Hours and location</a>
    </nav>
    <a class="btn btn--red foot__cta" href="{ORDER}">{i("bag")}Order Online</a>
  </div>
  <div class="wrap foot__legal">
    <p><b>Concept redesign by Greatodeal.</b> This is a design concept, not the official Grand Slam Pizza website. Address, hours and menu names come from grandslamvista.com; prices shown are sample prices. Photos are openly licensed stand-ins (<a href="credits.html">photo credits</a>).</p>
  </div>
</footer>

<!-- cart: opened by the visitor, never by itself -->
<button class="cartbar" id="cartbar" type="button" data-cart-open hidden>{i("cart")}<span id="cartbarText">View cart</span><b id="cartbarTotal">$0.00</b></button>
<p class="toast" id="toast" role="status" aria-live="polite" hidden></p>
<dialog class="cart" id="cart" aria-labelledby="cart-h">
  <div class="cart__in">
    <header class="cart__head"><h2 id="cart-h">Your order</h2><button type="button" class="cart__x" data-cart-close aria-label="Close cart">{i("close")}</button></header>
    <p class="cart__empty" id="cartEmpty">Your cart is empty. Pick a pizza from The Lineup or build your own.</p>
    <ul class="cart__list" id="cartList"></ul>
    <footer class="cart__foot">
      <p class="cart__sum"><span>Subtotal</span><b id="cartSum">$0.00</b></p>
      <a class="btn btn--red btn--lg cart__go" id="cartGo" href="{ORDER}">{i("bag")}Checkout</a>
      <p class="fine">Sample prices. This concept does not take payment: you finish the order on the next page.</p>
      <button type="button" class="cart__clear" id="cartClear">Empty the cart</button>
    </footer>
  </div>
</dialog>
<script type="application/json" id="menuData">{json.dumps(DATA, ensure_ascii=False)}</script>

<!-- phones: the three things people came for, always in reach -->
<nav class="dock" aria-label="Quick actions">
  <a class="dock__main" href="{ORDER}">{i("bag")}Order</a>
  <a data-call hidden href="#visit">{i("phone")}Call</a>
  <a data-nocall href="#lineup">{i("menu")}Menu</a>
  <a href="{MAPS}" rel="noopener">{i("pin")}Directions</a>
</nav>

<script src="main.js?v=5" defer></script>
</body>
</html>
'''
(ROOT / "site" / "index.html").write_text(html, encoding="utf-8", newline="\n")

# ---------- order.html: the whole order happens here, on this site ----------
HEADJS = re.search(r"<script>/\* decide before first paint.*?</script>", html, re.S).group(0)
ICON = re.search(r'<link rel="icon"[^>]*>', html).group(0)
quick = "\n".join(f'''          <li class="qa"><img src="img/{it["img"]}-420.webp" width="420" height="315" alt="" loading="lazy" decoding="async"><div><b>{it["name"]}</b><small>{("from $16.99" if "tops" in it else "$10.99")}</small></div><button type="button" class="btn btn--navy qa__add" data-add="{pid}">{i("plus")}Add<span class="sr"> {it["name"]}</span></button></li>''' for pid, it in DATA["items"].items() if "img" in it)
quickdeals = "\n".join(f'''          <li class="qa qa--deal"><span class="qa__tix" aria-hidden="true">{i("star")}</span><div><b>{name}</b><small>${p}.99 &middot; {what}</small></div><button type="button" class="btn btn--navy qa__add" data-add="deal-{p}">{i("plus")}Add<span class="sr"> {name}</span></button></li>''' for who, hot, name, what, p in DEALS)
order = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Order online | Grand Slam Pizza concept</title>
<meta name="description" content="Order Grand Slam Pizza for pickup or delivery. Concept page: no order is sent and nothing is charged.">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#0B1F3A">
<link rel="preload" href="fonts/alfa-slab-one-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="styles.css?v=5">
{ICON}
{HEADJS}
</head>
<body class="opage">
<a class="skip" href="#main">Skip to content</a>
{SPRITE}
<header class="head">
  <div class="wrap head__in">
    <a class="brand" href="./">
      {BALL}
      <span class="brand__name">Grand Slam<span>Pizza &middot; Vista, CA</span><span class="sr">, home</span></span>
    </a>
    <a class="btn btn--line ohead__back" href="./#lineup">{i("menu")}Back to menu</a>
  </div>
</header>

<main id="main">
<section class="ohero" aria-labelledby="ohero-h">
  <div class="wrap ohero__in">
    <div class="ohero__copy">
      <p class="eyebrow" id="oEyebrow">Order online</p>
      <h1 id="ohero-h">Step up to the&nbsp;plate</h1>
      <p class="ohero__sub" id="oSub">Four quick steps. Pickup or delivery.</p>
      <ol class="bases4" id="steps" aria-label="Order steps">
        <li class="is-on" aria-current="step"><b>1</b><span>Your order</span></li>
        <li><b>2</b><span>Pickup or delivery</span></li>
        <li><b>3</b><span>Your details</span></li>
        <li><b>4</b><span>Review</span></li>
      </ol>
    </div>
    <div class="ohero__stage" id="oStage">
      <picture class="ohero__still"><img src="img/pie-top-520.webp" srcset="img/pie-top-520.webp 520w, img/pie-top-900.webp 900w" sizes="(max-width: 759px) 60vw, 380px" width="900" height="900" alt="" decoding="async"></picture>
      <div class="ohero__gl" id="glOrder" aria-hidden="true"></div>
    </div>
  </div>
</section>

<div class="wrap oflow" id="oflow">
  <div class="osteps">
    <!-- 1 -->
    <section class="ostep is-on" data-step="0" aria-labelledby="s1-h">
      <h2 id="s1-h">Your order</h2>
      <p class="oempty" id="oEmpty">Nothing here yet. Add something below to start.</p>
      <ul class="cart__list olist" id="oList"></ul>
      <h3 class="oh3">Add to your order</h3>
      <ul class="qas">
{quick}
{quickdeals}
      </ul>
      <p class="fine">Pizzas are added as Large. Change sizes, or build your own, on the <a href="./#ondeck">menu page</a>. Sample prices.</p>
    </section>
    <!-- 2 -->
    <section class="ostep" data-step="1" aria-labelledby="s2-h" hidden>
      <h2 id="s2-h">Pickup or delivery</h2>
      <div class="ways2" role="radiogroup" aria-label="How do you want it">
        <label class="way"><input type="radio" name="way" value="pickup" checked><span>{i("bag")}<b>Pickup</b><small>1910 Shadowridge Dr #101, Vista</small></span></label>
        <label class="way"><input type="radio" name="way" value="delivery"><span>{i("truck")}<b>Delivery</b><small>Brought to your door</small></span></label>
      </div>
      <div class="ofield" id="addrBox" hidden>
        <label for="oAddr">Delivery address</label>
        <input id="oAddr" name="address" autocomplete="street-address" placeholder="Street and number">
        <label for="oApt" class="ofield__2">Apartment, gate code (optional)</label>
        <input id="oApt" name="apt" autocomplete="address-line2">
        <p class="oerr" id="oAddrErr" hidden>Please enter the delivery address.</p>
      </div>
      <fieldset class="owhen">
        <legend>When</legend>
        <label class="when"><input type="radio" name="when" value="asap" checked><span><b>As soon as possible</b><small id="asapText">About 20 to 25 minutes</small></span></label>
        <label class="when"><input type="radio" name="when" value="later"><span><b>Pick a time</b><small>Today or the next open day</small></span></label>
        <div class="ofield" id="slotBox" hidden><label for="oSlot">Time</label><select id="oSlot"></select></div>
      </fieldset>
      <p class="fine">Sample times and fees, worked out from the listed opening hours.</p>
    </section>
    <!-- 3 -->
    <section class="ostep" data-step="2" aria-labelledby="s3-h" hidden>
      <h2 id="s3-h">Your details</h2>
      <div class="ofield"><label for="oName">Name for the order</label><input id="oName" name="name" autocomplete="name" required><p class="oerr" id="oNameErr" hidden>Please enter a name.</p></div>
      <div class="ofield"><label for="oPhone">Mobile number</label><input id="oPhone" name="phone" type="tel" inputmode="tel" autocomplete="tel" required><p class="oerr" id="oPhoneErr" hidden>Please enter a 10 digit mobile number.</p></div>
      <div class="ofield"><label for="oNote">Note for the kitchen (optional)</label><textarea id="oNote" name="note" rows="2" placeholder="Well done, light sauce, no onions..."></textarea></div>
      <fieldset class="owhen">
        <legend>Payment</legend>
        <label class="when"><input type="radio" name="pay" value="counter" checked><span><b id="payCounter">Pay at the counter</b><small>Cash or card when you get your order</small></span></label>
        <label class="when"><input type="radio" name="pay" value="card"><span><b>Pay now by card</b><small>On the live site the payment provider's secure card form opens here</small></span></label>
      </fieldset>
      <fieldset class="owhen" id="tipBox">
        <legend>Tip</legend>
        <div class="tips">
          <label class="tip"><input type="radio" name="tip" value="0" checked><span>None</span></label>
          <label class="tip"><input type="radio" name="tip" value="10"><span>10%</span></label>
          <label class="tip"><input type="radio" name="tip" value="15"><span>15%</span></label>
          <label class="tip"><input type="radio" name="tip" value="20"><span>20%</span></label>
        </div>
      </fieldset>
      <p class="fine">This is a concept: what you type stays in this browser and is not sent anywhere.</p>
    </section>
    <!-- 4 -->
    <section class="ostep" data-step="3" aria-labelledby="s4-h" hidden>
      <h2 id="s4-h">Review and place your order</h2>
      <dl class="orev" id="oRev"></dl>
      <p class="fine">Concept only: placing the order shows the tracker, but no order is sent and nothing is charged.</p>
    </section>
    <div class="onav">
      <button type="button" class="btn btn--line-dark" id="oBack" hidden>Back</button>
      <button type="button" class="btn btn--red btn--lg" id="oNext">Continue{i("arrow")}</button>
    </div>
    <p class="oerr oerr--nav" id="oNavErr" role="alert" hidden></p>
  </div>

  <aside class="osum" aria-label="Order summary">
    <h2>Summary</h2>
    <ul class="osum__items" id="sumItems"></ul>
    <dl class="osum__nums">
      <div><dt>Subtotal</dt><dd id="sumSub">$0.00</dd></div>
      <div id="sumFeeRow" hidden><dt>Delivery</dt><dd id="sumFee">$3.99</dd></div>
      <div><dt>Estimated tax</dt><dd id="sumTax">$0.00</dd></div>
      <div id="sumTipRow" hidden><dt>Tip</dt><dd id="sumTip">$0.00</dd></div>
      <div class="osum__total"><dt>Total</dt><dd id="sumTotal">$0.00</dd></div>
    </dl>
    <p class="fine">Sample prices, tax and fees.</p>
  </aside>
</div>

<!-- after the order is placed -->
<section class="odone" id="oDone" hidden aria-labelledby="done-h">
  <div class="wrap odone__in">
    <p class="eyebrow">Order <span id="doneNo"></span></p>
    <h2 id="done-h" tabindex="-1">You are on the board<span id="doneName"></span></h2>
    <p class="odone__eta" id="doneEta"></p>
    <div class="track" id="track" role="status" aria-live="polite">
      <svg class="track__field" viewBox="0 0 300 300" aria-hidden="true">
        <path class="track__grass" d="M150 30 270 150 150 270 30 150Z"/>
        <path class="track__path" d="M150 270 270 150 150 30 30 150 150 270" pathLength="100"/>
        <path class="track__run" id="trackRun" d="M150 270 270 150 150 30 30 150 150 270" pathLength="100"/>
        <g class="track__bases"><rect x="138" y="258" width="24" height="24" transform="rotate(45 150 270)"/><rect x="258" y="138" width="24" height="24" transform="rotate(45 270 150)"/><rect x="138" y="18" width="24" height="24" transform="rotate(45 150 30)"/><rect x="18" y="138" width="24" height="24" transform="rotate(45 30 150)"/></g>
        <circle class="track__ball" id="trackBall" r="9" cx="150" cy="270"/>
      </svg>
      <ol class="track__steps" id="trackSteps">
        <li class="is-on"><b>Order in</b><span>The kitchen has your ticket</span></li>
        <li><b>On the bench</b><span>Dough stretched, toppings on</span></li>
        <li><b>In the oven</b><span>Baking until the cheese lets go</span></li>
        <li><b id="trackLast">Ready for pickup</b><span id="trackLastSub">Come and get it</span></li>
      </ol>
    </div>
    <dl class="orev orev--done" id="doneRev"></dl>
    <p class="odone__act"><a class="btn btn--red btn--lg" href="./">{i("arrow")}Back to the home page</a><button type="button" class="btn btn--line" id="doneAgain">Start a new order</button></p>
    <p class="fine">Concept only: the tracker is a demonstration at fast speed. No order was sent and nothing was charged.</p>
  </div>
</section>
</main>

<footer class="foot foot--mini"><div class="wrap"><p><b>Concept redesign by Greatodeal.</b> This is a design concept, not the official Grand Slam Pizza website. Sample prices, times and fees. Nothing typed here is sent anywhere.</p></div></footer>
<p class="toast" id="toast" role="status" aria-live="polite" hidden></p>
<script type="application/json" id="menuData">{json.dumps(DATA, ensure_ascii=False)}</script>
<script src="order.js?v=5" defer></script>
</body>
</html>
'''
(ROOT / "site" / "order.html").write_text(order, encoding="utf-8", newline="\n")
print("written", len(html) // 1024, "KB")
