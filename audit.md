# Audit of grandslamvista.com (the current site)

Checked on 17 December 2026. Every number here was measured that day; nothing is estimated.
Tools: Lighthouse 12 (3 runs on phone settings, 3 on computer settings, middle value shown) and a scripted browser that watched the page load.
Summary files are in `audit/data/` (the full Lighthouse reports are large and kept on our machine). Screenshots are in `audit/screenshots/`.

## 1. Scores

| Lighthouse score | Phone | Computer |
|---|---|---|
| Performance | 34 (runs: 34, 36, 29) | 43 (runs: 50, 41, 43) |
| Accessibility | 96 | 93 |
| Best practices | 79 | 78 |
| SEO | 92 | 92 |

## 2. Speed

| Measure | Phone | Computer |
|---|---|---|
| First thing painted (FCP) | 3.5 s | 1.6 s |
| Main content painted (LCP) | 7.0 s | 6.1 s |
| Layout shift (CLS) | 0.03 | 0.21 |
| Page frozen while loading (blocking time) | 1,757 ms | 211 ms |
| Ready to use (time to interactive) | 15.5 s | 6.2 s |
| Page weight | 2,779 KB | 7,343 KB |
| Files requested | 150 | 186 |

Where the phone weight goes: pictures 1,290 KB, scripts 742 KB, fonts 205 KB, styles 148 KB, the page itself 110 KB.

## 3. What gets in the visitor's way

1. **Loading screen.** A full-screen loader covers the whole phone screen from about 1.6 s until 7.3 to 8.2 s after the visit starts (3 runs). On a computer it stays until somewhere between 6 and 8 s. For those seconds nobody can read or tap anything.

   ![Loading screen on a phone](audit/screenshots/before-mobile-loader.jpg)

2. **Auto-slider.** The hero is a slider with 4 slides that changes every 5 seconds. The first slide on a phone is the rewards offer, not food and not ordering.

   ![First screen on a phone once loaded](audit/screenshots/before-mobile-after-loader.jpg)

3. **Birthday pop-up.** A "Birthday Club" pop-up appeared over the page in one of our phone sessions (screenshot below). In three other 60-second sessions it did not appear, so it does not show on every visit.

   ![Menu open, with the birthday pop-up](audit/screenshots/before-mobile-menu-open.jpg)

4. **Taps to order on a phone: 2.** There is no order button on the first phone screen. The visitor opens the menu (tap 1) and taps Order Now (tap 2) to reach the order page. On a computer there is one order link on the first screen.

5. **Phone number and address.** There is no tap-to-call link and no phone number in the text of the 6 pages we checked (home, about, order, catering, rewards, specials). The address is not in the visible text of the phone homepage; it is on the computer layout and in a map embed.

## 4. SEO basics

| Item | What we found |
|---|---|
| Title | "Best Pizza in Vista \| Grand Slam Pizza \| Pizza near me" (54 characters). Good. |
| Meta description | Present. |
| Canonical and social tags | Present (8 Open Graph tags). |
| H1 | One: "THE BEST PIZZA". |
| Other headings | 86 second-level headings on the phone homepage (96 on computer) and 27 third-level. Far too many for search engines or screen readers to see a structure. |
| Schema | Restaurant, WebSite and WebPage, with address and opening hours. No telephone in it. |
| Image alt text | 107 images, 43 of them with no alt text. |
| Failed Lighthouse checks | Low colour contrast, a wrong ARIA role, links with unclear text, third-party cookies. |

## 5. What is good and should be kept

- The brand: navy, red and cream, the stadium and game-day mood, the bold athletic lettering.
- The line "So good it's going, going, gone".
- The Lineup, the game-day deals, the rewards offer of a free medium pizza, and the Benchwarmers Beer Club.
- A correct title, description and Restaurant schema.

## 6. How the concept compares

The concept was measured the same way (3 runs each, middle value), with the 3D pizza switched on, and with the 3D showcase, the cart and the order page added on 17 December (version 5). The order page itself scored 90, 65 and 88 on a phone in three runs taken while the machine was busy; accessibility 100. It was measured on our own machine before going live, so the live numbers can move a little.

| Measure | Current site | Concept |
|---|---|---|
| Performance, phone | 34 | 96 (runs: 92, 97, 96, 97, 94). Earlier the same day, while the test machine was busy with other work, runs came out at 67 to 84; the previous version dropped the same way in the same minutes, so that was the machine. |
| Performance, computer | 43 | 99 (runs: 99, 92, 99) |
| Accessibility | 96 phone, 93 computer | 100 on both |
| Best practices | 79 phone, 78 computer | 100 on both |
| SEO | 92 | 100 when search engines are allowed in. The concept is hidden from search on purpose, so as shipped it scores 63. |
| Main content painted, phone | 7.0 s | 2.5 s |
| Ready to use, phone | 15.5 s | 2.5 s |
| Page frozen while loading, phone | 1,757 ms | 49 ms |
| Page weight, phone | 2,779 KB, 150 files | 403 KB, 13 files. Lighthouse reported 265 KB because it does not count the 3D file; we added its 138 KB. |
| Loading screen | About 6 seconds | None |
| Taps to reach ordering, phone | 2 | 1 |

![Phones side by side](deliverables/phones-side-by-side.jpg)

## 7. Limits of this audit

- Lighthouse uses a simulated slow phone, not a real one. Nothing here was tested on a real handset.
- Scores move a few points from run to run. That is why three runs are shown.
- We found three different phone numbers for the restaurant on other websites, so the concept shows no number until the right one is confirmed.
