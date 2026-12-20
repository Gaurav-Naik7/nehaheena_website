"""
Fundamental checks for the NehaHeena website.

Run locally from the project folder:
    python -m unittest discover -s tests -v

The same tests run automatically on GitHub for every push and pull request
(see .github/workflows/tests.yml). Uses only the Python standard library.
"""
import json
import re
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Pages that must always exist. Add new pages here when you create them.
REQUIRED_PAGES = [
    "index.html",
    "bridal-mehndi-pune.html",
    "rajasthani-mehndi-pune.html",
    "arabic-mehndi-pune.html",
    "gallery.html",
    "reviews.html",
    "areas-served.html",
    "achievements.html",
    "blog.html",
    "contact.html",
    "dark-bridal-mehndi-stain-tips.html",
    "bridal-mehndi-designs-2027.html",
    "when-to-book-mehndi-artist.html",
]

EXTERNAL = ("http://", "https://", "mailto:", "tel:", "data:", "javascript:", "//")


class PageParser(HTMLParser):
    """Collects the bits of a page the tests need."""

    def __init__(self):
        super().__init__()
        self.tags = []            # (tag, attrs dict)
        self.ids = set()
        self.title = ""
        self.h1_count = 0
        self.json_ld = []
        self._in_title = False
        self._in_jsonld = False
        self._buf = ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append((tag, a))
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "title":
            self._in_title = True
        if tag == "h1":
            self.h1_count += 1
        if tag == "script" and a.get("type") == "application/ld+json":
            self._in_jsonld, self._buf = True, ""

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "script" and self._in_jsonld:
            self.json_ld.append(self._buf)
            self._in_jsonld = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._in_jsonld:
            self._buf += data

    def find(self, tag, **attr_filter):
        return [a for t, a in self.tags if t == tag and all(a.get(k) == v for k, v in attr_filter.items())]


def site_pages():
    """All real pages (files starting with _ are local scratch files)."""
    return sorted(p for p in ROOT.glob("*.html") if not p.name.startswith("_"))


_cache = {}
def parse(page: Path) -> PageParser:
    if page not in _cache:
        p = PageParser()
        p.feed(page.read_text(encoding="utf-8"))
        _cache[page] = p
    return _cache[page]


def local_target(ref: str):
    """Split a local link into (file part, fragment). Returns None for external links."""
    if not ref or ref.startswith(EXTERNAL):
        return None
    path, _, frag = ref.partition("#")
    path = path.split("?")[0]
    return path, frag


class TestPagesExist(unittest.TestCase):
    def test_required_pages_exist(self):
        missing = [p for p in REQUIRED_PAGES if not (ROOT / p).exists()]
        self.assertEqual(missing, [], f"Missing pages: {missing}")

    def test_core_assets_exist(self):
        for f in ["css/style.css", "js/main.js", "sitemap.xml", "robots.txt", "images/favicon.svg"]:
            self.assertTrue((ROOT / f).exists(), f"Missing {f}")


class TestPageBasics(unittest.TestCase):
    """Every page needs the basics browsers and Google expect."""

    def test_each_page_has_seo_basics(self):
        for page in site_pages():
            with self.subTest(page=page.name):
                html = page.read_text(encoding="utf-8")
                p = parse(page)
                self.assertTrue(html.lstrip().lower().startswith("<!doctype html>"), "missing <!DOCTYPE html>")
                self.assertTrue(p.find("html", lang="en"), 'missing <html lang="en">')
                self.assertIn("NehaHeena", p.title, "title should contain the brand name")
                self.assertTrue(10 <= len(p.title.strip()) <= 70, f"title length {len(p.title.strip())} (aim for 10–70)")
                desc = p.find("meta", name="description")
                self.assertTrue(desc and len(desc[0].get("content", "")) >= 50, "meta description missing or too short")
                self.assertTrue(p.find("meta", name="viewport"), "missing mobile viewport tag")
                self.assertTrue(p.find("link", rel="canonical"), "missing canonical link")
                self.assertEqual(p.h1_count, 1, "each page should have exactly one <h1>")

    def test_titles_and_descriptions_are_unique(self):
        titles, descs = {}, {}
        for page in site_pages():
            p = parse(page)
            titles.setdefault(p.title.strip(), []).append(page.name)
            d = p.find("meta", name="description")[0]["content"]
            descs.setdefault(d, []).append(page.name)
        self.assertEqual({t: v for t, v in titles.items() if len(v) > 1}, {}, "duplicate <title>s")
        self.assertEqual({d: v for d, v in descs.items() if len(v) > 1}, {}, "duplicate meta descriptions")

    def test_every_page_loads_stylesheet_and_script(self):
        for page in site_pages():
            with self.subTest(page=page.name):
                p = parse(page)
                self.assertTrue(p.find("link", rel="stylesheet", href="css/style.css"), "css/style.css not linked")
                self.assertTrue(p.find("script", src="js/main.js"), "js/main.js not loaded")

    def test_structured_data_is_valid_json(self):
        for page in site_pages():
            for i, block in enumerate(parse(page).json_ld):
                with self.subTest(page=page.name, block=i):
                    data = json.loads(block)
                    self.assertIn("@context", data)
                    self.assertIn("@type", data)


class TestLinksAndImages(unittest.TestCase):
    def test_no_broken_internal_links_or_images(self):
        broken = []
        for page in site_pages():
            p = parse(page)
            for tag, a in p.tags:
                for attr in ("href", "src"):
                    t = local_target(a.get(attr, ""))
                    if not t:
                        continue
                    path, frag = t
                    target = (ROOT / path) if path else page
                    if not target.exists():
                        broken.append(f"{page.name}: {attr}='{a[attr]}' (file not found)")
                    elif frag and target.suffix == ".html" and frag not in parse(target).ids:
                        broken.append(f"{page.name}: {attr}='{a[attr]}' (no id='{frag}')")
        self.assertEqual(broken, [], "\n" + "\n".join(broken))

    def test_css_references_exist(self):
        css = (ROOT / "css/style.css").read_text(encoding="utf-8")
        missing = []
        for ref in re.findall(r'url\(["\']?([^"\')]+)["\']?\)', css):
            if ref.startswith("data:") or ref.startswith(EXTERNAL):
                continue
            if not (ROOT / "css" / ref).resolve().exists():
                missing.append(ref)
        self.assertEqual(missing, [], f"Files used in style.css not found: {missing}")

    def test_images_have_alt_text(self):
        """Content photos need a real description (helps Google & screen readers).
        Decorative ornaments may use alt="" on purpose."""
        problems = []
        for page in site_pages():
            for a in parse(page).find("img"):
                src = a.get("src", "")
                if "alt" not in a:
                    problems.append(f"{page.name}: {src} has no alt attribute")
                elif not a["alt"].strip() and "ornaments/" not in src and src:
                    problems.append(f"{page.name}: {src} has empty alt text")
        self.assertEqual(problems, [], "\n" + "\n".join(problems))

    def test_svg_images_are_valid(self):
        bad = []
        for svg in (ROOT / "images").rglob("*.svg"):
            try:
                ET.parse(svg)
            except ET.ParseError as e:
                bad.append(f"{svg.relative_to(ROOT)}: {e}")
        self.assertEqual(bad, [], "\n" + "\n".join(bad))


class TestNavigation(unittest.TestCase):
    @staticmethod
    def nav_html(page):
        html = page.read_text(encoding="utf-8")
        start, end = html.index('<nav class="main-nav"'), html.index("</nav>")
        return html[start:end].replace(' class="active"', "")

    def test_menu_is_identical_on_every_page(self):
        reference = self.nav_html(ROOT / "index.html")
        for page in site_pages():
            with self.subTest(page=page.name):
                self.assertEqual(self.nav_html(page), reference, "menu differs from index.html")

    def test_menu_contains_key_pages(self):
        nav = self.nav_html(ROOT / "index.html")
        for target in ["index.html", "bridal-mehndi-pune.html", "rajasthani-mehndi-pune.html",
                       "arabic-mehndi-pune.html", "gallery.html", "reviews.html", "contact.html"]:
            self.assertIn(f'href="{target}"', nav, f"menu should link to {target}")


class TestSitemap(unittest.TestCase):
    def test_sitemap_lists_every_page(self):
        tree = ET.parse(ROOT / "sitemap.xml")
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        listed = {loc.text.rsplit("/", 1)[-1] or "index.html" for loc in tree.findall(".//s:loc", ns)}
        pages = {p.name for p in site_pages()}
        self.assertEqual(sorted(pages - listed), [], "pages missing from sitemap.xml")
        self.assertEqual(sorted(listed - pages), [], "sitemap.xml lists pages that don't exist")


class TestBusinessDetails(unittest.TestCase):
    def test_whatsapp_number_format(self):
        js = (ROOT / "js/main.js").read_text(encoding="utf-8")
        m = re.search(r'WHATSAPP_NUMBER\s*=\s*"([^"]*)"', js)
        self.assertIsNotNone(m, "WHATSAPP_NUMBER not found in js/main.js")
        self.assertRegex(m.group(1), r"^91\d{10}$", "should be 91 followed by the 10-digit mobile number, digits only")

    def test_enquiry_form_has_required_fields(self):
        p = parse(ROOT / "contact.html")
        self.assertTrue(p.find("form", id="enquiry-form"), "enquiry form missing on contact.html")
        for field in ["name", "phone", "service"]:
            matches = [a for t, a in p.tags if t in ("input", "select") and a.get("name") == field]
            with self.subTest(field=field):
                self.assertTrue(matches, f"form field '{field}' missing")
                self.assertIn("required", matches[0], f"form field '{field}' should be required")

    def test_review_count_matches_text(self):
        """'Read all 15 reviews' etc. must match the number of reviews on reviews.html."""
        html = (ROOT / "reviews.html").read_text(encoding="utf-8")
        actual = html.count('<figure class="review')
        self.assertGreater(actual, 0, "no reviews found on reviews.html")
        wrong = []
        for page in site_pages():
            for n in re.findall(r"(\d+)\s+reviews", page.read_text(encoding="utf-8"), flags=re.I):
                if int(n) != actual:
                    wrong.append(f"{page.name} says {n} reviews")
        self.assertEqual(wrong, [], f"reviews.html has {actual} reviews, but: {wrong}")


if __name__ == "__main__":
    unittest.main()
