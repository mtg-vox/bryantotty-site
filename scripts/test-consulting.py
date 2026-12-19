"""Production consulting-page regression checks; no network or submissions."""
from pathlib import Path
from html.parser import HTMLParser
import json
import re
import unittest
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parent.parent

class Document(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.elements = []
        self.feed(source)
    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))

class ConsultingReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = ROOT / 'consulting.html'

    def test_public_page_has_no_internal_preview_or_private_details(self):
        self.assertTrue(self.page.exists(), 'Production consulting page is missing')
        text = self.page.read_text()
        for forbidden in ('PRIVATE PILOT', 'Private pilot.', 'PREVIEW MY INQUIRY', 'noindex', 'http://127.0.0.1', '/home/', 'Nothing has been sent', 'inquiry-result', 'data-interest='):
            self.assertNotIn(forbidden, text)
        self.assertIn('Put AI agents to work.', text)
        self.assertIn('Illustrative Architecture — Scoped Document &amp; Reporting Agent', text)
        self.assertNotIn('href="projects/shadowscan-ai.html"', text)

    def test_planning_callout_is_evergreen(self):
        text = self.page.read_text()
        self.assertIn('Planning for the future?', text)
        self.assertNotRegex(text, r'Planning for \d{4}')
        self.assertNotIn('2027', text)

    def test_public_contact_uses_existing_channel_without_new_collection(self):
        doc = Document(self.page.read_text())
        self.assertFalse(any(tag == 'form' for tag, _ in doc.elements))
        self.assertTrue(any(tag == 'a' and attrs.get('href') == 'contact.html?type=business' for tag, attrs in doc.elements))
        self.assertIn('formspree.io/f/', (ROOT / 'contact.html').read_text())
        script = (ROOT / 'consulting.js').read_text()
        for forbidden in ('fetch(', 'FormData', 'localStorage', 'sessionStorage', 'clipboard', 'consulting-inquiry'):
            self.assertNotIn(forbidden, script)

    def test_independent_provider_is_clear_without_employer_focused_sales_copy(self):
        page = self.page.read_text()
        self.assertIn('Independent, vendor-neutral consulting by Bryan Totty. Company names reflect professional background.', page)
        self.assertIn('Python and PowerShell automation, API integrations, Azure security controls, and AI agent architecture', page)
        self.assertNotIn('not provided by, sponsored by, or endorsed by any employer', page)
        self.assertIn('href="privacy.html#independent-consulting"', page)
        terms = (ROOT / 'privacy.html').read_text()
        self.assertIn('id="independent-consulting"', terms)
        self.assertIn('do not indicate sponsorship, endorsement, or involvement in consulting engagements', terms)
        self.assertIn('A consulting engagement requires a separate written agreement', terms)

    def test_shared_header_and_footer_are_unchanged(self):
        page = self.page.read_text()
        home = (ROOT / 'index.html').read_text()
        for tag in ('nav', 'footer'):
            pattern = rf'<{tag}\b[^>]*>.*?</{tag}>'
            actual = re.search(pattern, page, re.S)
            expected = re.search(pattern, home, re.S)
            assert actual is not None and expected is not None
            # Same markup as the homepage except for which link shows the active (bright) state.
            normalize = lambda s: re.sub(r'class="text-white(?:/80)? ', 'class="', s)
            self.assertEqual(normalize(actual.group()), normalize(expected.group()))

    def test_consulting_is_in_every_page_header_mobile_menu_and_footer(self):
        pages = sorted(ROOT.glob('*.html')) + sorted((ROOT / 'blog').glob('*.html')) + sorted((ROOT / 'projects').glob('*.html'))
        self.assertGreater(len(pages), 15)
        for path in pages:
            text = path.read_text()
            prefix = '../' if path.parent != ROOT else ''
            href = f'href="{prefix}consulting.html"'
            nav = re.search(r'<nav\b.*?</nav>', text, re.S)
            footer = re.search(r'<footer\b.*?</footer>', text, re.S)
            with self.subTest(page=str(path.relative_to(ROOT))):
                assert nav is not None and footer is not None
                self.assertEqual(nav.group().count(href), 2, 'desktop header and mobile menu')
                self.assertEqual(footer.group().count(href), 1, 'footer')
                # The 8-item desktop nav needs >=1024px; tablets use the hamburger menu.
                self.assertIn('class="hidden lg:flex gap-8', nav.group())
                self.assertIn('class="lg:hidden text-white"', nav.group())
                self.assertIn('class="hidden lg:hidden border-t', nav.group())
                self.assertNotRegex(nav.group(), r'\bmd:(?:flex|hidden)\b')
                # Consulting sits directly after Creative everywhere.
                for region in (nav.group(), footer.group()):
                    self.assertRegex(region, rf'{prefix}creative\.html"[^>]*>Creative</a>\s*<a {re.escape(href)}[^>]*>Consulting</a>')

    def test_active_state_marks_current_page_only(self):
        nav = re.search(r"<nav\b.*?</nav>", self.page.read_text(), re.S).group()  # type: ignore[union-attr]
        self.assertIn('<a href="consulting.html" class="text-white hover:text-glow transition-colors duration-300">Consulting</a>', nav)
        self.assertIn('<a href="/" class="text-white/80 hover:text-glow transition-colors duration-300">Home</a>', nav)
        creative = re.search(r'<nav\b.*?</nav>', (ROOT / 'creative.html').read_text(), re.S).group()
        self.assertNotRegex(creative, r'consulting\.html" class="text-white ')

    def test_metadata_assets_fragments_and_service_data(self):
        text = self.page.read_text()
        doc = Document(text)
        ids = [a['id'] for _, a in doc.elements if 'id' in a]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(sum(t == 'h1' for t, _ in doc.elements), 1)
        self.assertIn('<link rel="canonical" href="https://bryantotty.com/consulting.html">', text)
        self.assertIn('property="og:url" content="https://bryantotty.com/consulting.html"', text)
        self.assertIn('property="og:image" content="https://bryantotty.com/images/about/suite-square.jpg"', text)
        ld = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S)]
        graph = next(x['@graph'] for x in ld if '@graph' in x)
        types = {x['@type']: x for x in graph}
        self.assertTrue({'Person', 'ProfessionalService', 'FAQPage'}.issubset(types))
        from html import unescape
        clean = lambda s: ' '.join(unescape(re.sub('<[^>]+>', '', s)).split())
        faqs = [(clean(q), clean(a)) for q, a in re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>', text, re.S)]
        self.assertEqual(len(faqs), 10)
        self.assertEqual(faqs, [(x['name'], x['acceptedAnswer']['text']) for x in types['FAQPage']['mainEntity']])
        for tag, attrs in doc.elements:
            for key in ('href', 'src'):
                ref = attrs.get(key, '')
                if not ref or ref.startswith(('https:', 'http:', 'mailto:', 'data:')):
                    continue
                path = urlsplit(ref)
                if not path.path and path.fragment:
                    self.assertIn(path.fragment, ids)
                elif path.path != '/':
                    self.assertTrue((ROOT / unquote(path.path).lstrip('/')).is_file(), ref)

    def test_consulting_is_discoverable_and_in_generated_artifacts(self):
        self.assertIn('href="consulting.html"', (ROOT / 'index.html').read_text())
        for name in ('sitemap.xml', 'llms.txt', 'llms-full.txt'):
            self.assertIn('https://bryantotty.com/consulting.html', (ROOT / name).read_text(), name)

if __name__ == '__main__':
    unittest.main()