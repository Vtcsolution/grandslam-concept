# Grand Slam Pizza: concept redesign by Greatodeal

A design concept for DerbyFlow. Not the restaurant's official site. Sample prices, stand-in photos.

## What is here
- `site/` the pages. `index.html` and `order.html` are written by `tools/page.py`; `order.js` runs the order page; `styles.css`, `main.js`, `fonts/`, `img/`, `credits.html`.
- `site/js/` the 3D pizza: `scene.js` (small, page side), `scene-worker.js` (draws in the background), `scene-core.js` (same drawing on the page, for browsers that cannot draw in the background).
- `tools/build/` the 3D source (`src/`) and `build.sh` to rebuild `site/js/`.
- `tools/images.py` turns the stand-in photos into AVIF and WebP.
- `audit.md` the audit of the current site, with `audit/data/` (raw Lighthouse files) and `audit/screenshots/`.
- `deliverables/` the Before vs After page (PDF and PNG), the two screen recordings, the phones side by side, and the note for Jahan.
- `screenshots/` the page at 375, 768, 1280 and 1440 wide.
- `DESIGN-DIRECTION.md` the design direction the page was built to.
- `deploy/nginx.conf` server settings for grandslam-concept.greatodeal.tech.

## Update the server
`cd /var/www/grandslam-concept && git pull`

When a script or style file changes, raise the `?v=` number (in `tools/page.py`, `site/main.js`, `tools/build/src/scene.js` and `tools/build/build.sh`) so browsers fetch the new file.

## How the 3D stays fast
- The page and the Order button show first. The 3D file is fetched only after the page has loaded.
- The 3D draws in a background worker, so the page never freezes while it starts.
- The same one 3D canvas is used by the hero, the Now batting showcase and the builder; it moves to whichever is on screen.
- Weak phones, browsers without 3D, and visitors who ask for less motion get a still picture of the same pizza instead. Add `?still` to the address to see that version.
- The 3D pauses when it is off screen or the tab is hidden, and steps down by itself if frames get slow.

## Cart
The cart lives in the visitor's browser only (`localStorage`). Nothing is sent and nothing is charged. Checkout goes to `order.html` on this site: four steps (order, pickup or delivery, details, review) and then an animated tracker. It is a demonstration: no order is sent, no payment is taken, and what the visitor types is not stored. No link on the site goes to the restaurant's own domain. Menu, sizes and sample prices are in `tools/page.py` (`PIES`, `SIZES`, `PIE3D`, `DEALS`).

## Before it could go live for a real restaurant
- The restaurant's own photos in place of the stand-ins (listed in `site/credits.html`).
- The confirmed phone number: put it in `data-phone` on `<body>` and the Call buttons appear.
- Connect the order page to a real ordering and payment system (today placing an order only shows the tracker).
- Real prices. Menu names, address, hours and the order link already come from grandslamvista.com.
- DerbyFlow sign-up: the form `#join` has `data-derbyflow="rewards-signup"`; connect it and remove the demo message in `main.js`.
- Allow search engines: change the robots line in `tools/page.py` and in `deploy/nginx.conf`.

## Make things again
- Page: `python tools/page.py`
- 3D: `bash tools/build/build.sh` (needs Node; run `npm install` in `tools/build` once)
- Pictures and PDFs: `python shots.py` and `python deliverables/make_pdfs.py` (need Python with Playwright)
- Scores: `bash audit/lh_live.sh <address> <name>` then `python audit/sum.py <name>`
