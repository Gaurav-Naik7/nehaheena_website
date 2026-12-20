# NehaHeena — Website

Open `index.html` in your browser. No server or installation needed.

## Pages
| File | Purpose |
|---|---|
| index.html | Home: bio, services, gallery preview, reviews, booking steps, blog preview |
| bridal-mehndi-pune.html | Bridal service page (packages, gallery, FAQs) |
| rajasthani-mehndi-pune.html | Rajasthani / Marwari service page |
| arabic-mehndi-pune.html | Arabic service page (Indo-Arabic as one style) |
| reviews.html | All 15 real client reviews from WedMeGood |
| areas-served.html | Pune / PCMC areas, travel charges, map |
| gallery.html | Full gallery with filters + click-to-zoom |
| achievements.html | Awards & press (currently sample text) |
| blog.html + 3 article pages | Articles (generic drafts — make them personal) |
| contact.html | Contact details + enquiry form that opens WhatsApp |

## Mock data to replace (search for these)
- Phone: `+91 90000 00000` / `919000000000` (also set `WHATSAPP_NUMBER` at the top of `js/main.js`)
- Email: `hello@nehaheena.in`
- Address: `Baner, Pune 411045`
- Social links: `instagram.com/nehaaheena`, `facebook.com/nehaheena`, `youtube.com/@nehaheena`
- Google review link: `g.page/r/your-google-review-link`
- Domain: `www.nehaheena.in` (in `<link rel="canonical">`, sitemap.xml, robots.txt)
- Prices, achievements, "500+ brides", "10+ years" — sample text
- Reviews are REAL (15 reviews from WedMeGood, word for word). To add a new one, copy a
  `<figure class="review">` block in reviews.html and update the "15 reviews" counts.

## Adding your photos
1. Copy photos into `images/` (or `images/gallery/`). Use descriptive file names,
   e.g. `bridal-mehndi-couple-portrait-pune.jpg`. Resize to ~1200px wide and keep under ~300 KB.
2. In the HTML, change the `src` of the placeholder (e.g. `images/gallery/bridal-1.svg`)
   to your photo, and update the `alt` text and `<figcaption>` to describe it:
   "Bridal mehndi with couple portrait, Pune wedding".
3. To add a gallery photo, copy one `<figure class="gallery-item">` block in `gallery.html`;
   `data-category` (bridal / rajasthani / arabic) controls the filter.

## Automatic tests
Run them on your computer from this folder:

    python -m unittest discover -s tests -v

They check: required pages exist · no broken links or images · every page has a title,
description and one `<h1>` · titles are unique · photos have alt text · SVG images are valid ·
the menu is the same on every page · sitemap.xml lists every page · the WhatsApp number format ·
the contact form's required fields · the review count text matches reviews.html.

When you add a new page, add it to `REQUIRED_PAGES` in `tests/test_site.py` and to `sitemap.xml`.

### On GitHub
`.github/workflows/tests.yml` runs the tests on every push and pull request to `main`.
To **block merging until tests pass** (one-time setup on github.com):
1. Repository → **Settings → Branches → Add branch ruleset** (or "Add rule") for `main`.
2. Turn on **Require a pull request before merging**.
3. Turn on **Require status checks to pass**, and add the check named **tests**
   (it appears in the list after the workflow has run once).
4. Save. From then on, changes go through a pull request and can only be merged when the tests are green.

### Before every commit (on your computer)
`.githooks/pre-commit` runs the tests whenever you commit, and stops the commit if any fail.
It is switched on per computer with one command (already done on this one; repeat after a fresh clone):

    git config core.hooksPath .githooks

Emergency skip (not recommended): `git commit --no-verify`. GitHub will still run the tests.
