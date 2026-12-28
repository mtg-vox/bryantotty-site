# bryantotty.com

Source for [bryantotty.com](https://bryantotty.com) — the personal website of Bryan Totty.

A portfolio and hub covering technology (cloud security engineering), markets (trading and investing), creative work (music, fashion, and brand building), and speaking engagements.

## SEO and AI search

Social previews: link each post from its section listing using `href="projects/slug.html"` or `href="blog/slug.html"`. The SEO build uses the card’s JPEG/PNG `<img src>` for Open Graph and X. For CSS, SVG, WebP or AVIF cards, export the same visual to PNG/JPEG and put `data-share-image="images/projects/slug/social.png"` (or the corresponding blog path) on the card link. Keep exports in sync when changing artwork. The homepage keeps the suit portrait. Run `npm run seo:check` before publishing; GitHub Pages serves the committed HTML directly.

Run `npm run seo` after adding or editing any page. It reads the HTML pages and regenerates
`sitemap.xml`, `llms.txt`, `llms-full.txt`, `feed.xml`, and breadcrumb JSON-LD, then fails if any
page is missing a title, description, canonical, Open Graph tags, valid JSON-LD, or image alt/size.
Edit the `llms.txt` bio in `seo/llms-intro.md`; do not edit generated files by hand.

## Consulting page

`consulting.html` uses the existing site's header and footer and routes inquiries to
`contact.html?type=business`; it does not collect information through a separate form.
Run `python3 scripts/test-consulting.py -v`, `node --check consulting.js`,
`npm run build:css`, and `npm run seo` before release. Keep preview notices, test
inquiries, private addresses, and local preview-service configuration out of public artifacts.
