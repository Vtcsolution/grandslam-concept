# Grand Slam Pizza: concept redesign by Greatodeal

A design concept for DerbyFlow. Not the restaurant's official site. Sample prices and hours.

## What is here
- `site/` the page: `index.html`, `styles.css`, `main.js`, `fonts/`. No build step. Open `index.html` to see it.
- `DESIGN-DIRECTION.md` the design direction the page was built to.
- `deliverables/` the Before vs After page and the note for Jahan (PDF and PNG).
- `screenshots/` the page at 375, 768, 1280 and 1440 wide (first screen and whole page).
- `deploy/nginx.conf` server settings for grandslam-concept.greatodeal.tech.

## Put it on the server
1. Point the name `grandslam-concept.greatodeal.tech` to the server (an A record, same address as the other demos).
2. Copy this folder to `/var/www/grandslam-concept`.
3. `cp /var/www/grandslam-concept/deploy/nginx.conf /etc/nginx/sites-available/grandslam-concept`
4. `ln -s /etc/nginx/sites-available/grandslam-concept /etc/nginx/sites-enabled/ && nginx -t && systemctl reload nginx`
5. `certbot --nginx -d grandslam-concept.greatodeal.tech`

## Before it could go live for a real restaurant
- Real photos in every marked photo slot (the shot and size are written on each).
- The real ordering link on every "Order" button (now `#order`).
- DerbyFlow sign-up: the form `#join` has `data-derbyflow="rewards-signup"`; replace its `action` and remove the demo message in `main.js`.
- Real address, phone, hours and a live map.

## Make the pictures and PDFs again
`python shots.py` and `python deliverables/make_pdfs.py` (need Python with Playwright).
