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
        self.assertIn('Illustrative workflow—not a client case study', text)
        self.assertNotIn('href="projects/shadowscan-ai.html"', text)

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
        self.assertIn('Independent consulting by Bryan Totty. Company names reflect professional background.', page)
        self.assertIn('My background includes Python and PowerShell automation', page)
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
            self.assertEqual(actual.group(), expected.group())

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
        self.assertTrue(any(x.get('@type') == 'Service' for x in ld))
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
