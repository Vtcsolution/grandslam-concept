"""Writes site/index.html. Run after changing copy here: python tools/page.py"""
import pathlib, re, json
ROOT = pathlib.Path(__file__).resolve().parents[1]
old = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
SPRITE = re.search(r'<svg width="0" height="0" class="sprite".*?</svg>', old, re.S).group(0)
if "i-plus" not in SPRITE:
    SPRITE = SPRITE.replace("</svg>", '  <symbol id="i-plus" viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></symbol>\n  <symbol id="i-beer" viewBox="0 0 24 24"><path d="M6 8h10v11a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V8ZM16 11h2a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2h-2M6 8a3 3 0 0 1 3-4 3.500 3.500 0 0 1 6 0 2.500 2.500 0 0 1 1 4M9.500 12v5M12.500 12v5"/></symbol>\n</svg>')
BALL = re.search(r'<svg class="brand__ball".*?</svg>', old, re.S).group(0)
ORDER = "https://grandslamvista.com/order/"; SITE = "https://grandslamvista.com"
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
          <a class="card__go" href="{ORDER}">Order<span class="sr"> {name}</span>{i("arrow")}</a>
        </div>
      </li>''' for n, (pid, img, name, desc, price, tag, tcls, alt) in enumerate(PIES, 1))
DEALS = [("For two", "", "Double Play", "Small 2-topping pizza, 6 wings or 4 tenders, and 2 pints of select draft beer.", "29"), ("Family", "", "The 4-Bagger", "Medium 2-topping pizza, small garden salad, 4-piece garlic bread and 1 lb of spaghetti.", "39"),
         ("Kickoff", "hot", "Game Day", "Large 2-topping pizza, 8 wings or 6 tenders, and a pitcher of select draft beer.", "49"), ("The crew", "", "Watch Party Pack", "Two large 2-topping pizzas, large garden salad, and 12 wings or 8 tenders.", "69")]
tickets = "\n".join(f'''      <li class="ticket{" ticket--hot" if hot else ""} reveal">
        <div class="ticket__main"><p class="ticket__for">{who}</p><h3>{name}</h3><p>{what}</p></div>
        <div class="ticket__stub"><span class="ticket__price"><sup>$</sup>{p}<sup>.99</sup></span><a class="ticket__go" href="{ORDER}">Order<span class="sr"> {name}</span></a></div>
      </li>''' for who, hot, name, what, p in DEALS)
TOPS = [("pepperoni", "Pepperoni"), ("sausage", "Sausage"), ("mushroom", "Mushrooms"), ("pepper", "Bell peppers"), ("olive", "Black olives"), ("onion", "Red onion"), ("jalapeno", "Jalape&ntilde;os")]
chips = "\n".join(f'          <button type="button" class="top" data-top="{k}" aria-pressed="{"true" if k == "pepperoni" else "false"}"><span class="top__dot top__dot--{k}" aria-hidden="true"></span>{n}<span class="top__plus" aria-hidden="true">{i("plus")}</span></button>' for k, n in TOPS)
HOURS = [(1, "Mon", "11:00 am to 8:00 pm"), (2, "Tue", "11:00 am to 8:00 pm"), (3, "Wed", "11:00 am to 8:00 pm"), (4, "Thu", "11:00 am to 8:00 pm"), (5, "Fri", "11:00 am to 9:00 pm"), (6, "Sat", "11:00 am to 9:00 pm"), (0, "Sun", "11:00 am to 8:00 pm")]
hours = "\n".join(f'          <tr data-day="{d}"><th scope="row">{n}</th><td>{t}</td></tr>' for d, n, t in HOURS)
SCHEMA = {"@context": "https://schema.org", "@type": "Restaurant", "name": "Grand Slam Pizza", "url": SITE + "/", "servesCuisine": ["Pizza", "Chicago tavern style pizza", "Wings"], "priceRange": "$$",
  "address": {"@type": "PostalAddress", "streetAddress": "1910 Shadowridge Dr #101", "addressLocality": "Vista", "addressRegion": "CA", "postalCode": "92081", "addressCountry": "US"},
  "hasMenu": SITE + "/menu/", "acceptsReservations": False, "potentialAction": {"@type": "OrderAction", "target": ORDER, "deliveryMethod": ["http://purl.org/goodrelations/v1#DeliveryModePickUp", "http://purl.org/goodrelations/v1#DeliveryModeOwnFleet"]},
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
<link rel="stylesheet" href="styles.css?v=3">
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
    <a class="brand" href="#top" aria-label="Grand Slam Pizza · Vista, CA: home">
      {BALL}
      <span class="brand__name" aria-hidden="true">Grand Slam<span>Pizza &middot; Vista, CA</span></span>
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
    <p class="sec__more"><a class="btn btn--navy" href="{SITE}/menu/">See the full menu{i("arrow")}</a><span class="fine">Sample prices. Photos are stand-ins until the restaurant's own are shot.</span></p>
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
      <a class="btn btn--red btn--lg build__go" href="{ORDER}">{i("bag")}Order this pizza</a>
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
    <a class="btn btn--line" href="{SITE}/benchwarmers/">Join the club{i("arrow")}</a>
    <p class="fine fine--light">For guests 21 and over.</p>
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
      <div class="visit__btns">
        <a class="btn btn--red" href="{SITE}/catering/">Request a catering quote</a>
      </div>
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

<!-- phones: the three things people came for, always in reach -->
<nav class="dock" aria-label="Quick actions">
  <a class="dock__main" href="{ORDER}">{i("bag")}Order</a>
  <a data-call hidden href="#visit">{i("phone")}Call</a>
  <a data-nocall href="#lineup">{i("menu")}Menu</a>
  <a href="{MAPS}" rel="noopener">{i("pin")}Directions</a>
</nav>

<script src="main.js?v=3" defer></script>
</body>
</html>
'''
(ROOT / "site" / "index.html").write_text(html, encoding="utf-8", newline="\n")
print("written", len(html) // 1024, "KB")
