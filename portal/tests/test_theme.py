"""Theme layer, server-rendered theme attributes, footer placement and colour hygiene."""
import re
import tempfile
import unittest
from pathlib import Path

from portal.backend.web import create_app

PORTAL = Path(__file__).resolve().parents[1]
STYLE_ATTR = re.compile(r'style="([^"]*)"', re.S)
RAW_COLOUR = re.compile(r"#[0-9a-fA-F]{3,8}\b")


def top_level_parts(selector):
    parts, depth, current = [], 0, ""
    for char in selector:
        depth += (char == "(") - (char == ")")
        if char == "," and depth == 0:
            parts.append(current.strip())
            current = ""
        else:
            current += char
    return [part for part in parts + [current.strip()] if part]


class ThemeTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.app = create_app({
            "TESTING": True, "PRODUCTION": False, "BACKEND_MODE": "local",
            "DATABASE": str(Path(directory.name) / "test.sqlite"),
            "SECRET_KEY": "theme-test-only-secret",
            "ADMIN_PASSWORD": "sample-admin-test-password", "ADMIN_PASSWORD_HASH": "",
        })
        self.client = self.app.test_client()

    def _login_admin(self):
        token = re.search(r'name="csrf-token" content="([^"]+)"', self.client.get("/login").text).group(1)
        self.client.post("/login", data={"csrf_token": token, "login_type": "admin", "password": "sample-admin-test-password"})

    def test_light_is_the_default_render(self):
        page = self.client.get("/login").text
        self.assertIn('<html lang="en">', page)
        self.assertIn('name="apple-mobile-web-app-status-bar-style" content="default"', page)
        self.assertIn('theme-dark.css', page)

    def test_dark_cookie_renders_dark_attributes(self):
        self.client.set_cookie("av_theme", "dark")
        page = self.client.get("/login").text
        self.assertIn('<html lang="en" data-theme="dark">', page)
        self.assertIn('name="apple-mobile-web-app-status-bar-style" content="black"', page)
        self.assertIn('name="theme-color" content="#211e22"', page)

    def test_brand_story_only_on_home_pages(self):
        self._login_admin()
        self.assertIn("Why Alder &amp; Vane?", self.client.get("/").text)
        for path in ("/trades", "/clients", "/payments", "/holdings", "/charts", "/settings", "/analysis"):
            with self.subTest(path=path):
                self.assertNotIn("Why Alder &amp; Vane?", self.client.get(path).text)

    def test_dark_layer_only_contains_dark_rules(self):
        css = (PORTAL / "static" / "theme-dark.css").read_text(encoding="utf-8")
        css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        css = re.sub(r"@media print\s*\{.*\}\s*$", "", css, flags=re.S)
        selectors = [s.strip() for s in re.findall(r"([^{}]+)\{", css) if s.strip() and not s.strip().startswith("@")]
        for selector in selectors:
            for part in top_level_parts(selector):
                self.assertTrue(part.startswith('[data-theme="dark"]'), part)

    def test_templates_have_no_unbridged_colours(self):
        offenders = []
        for template in sorted((PORTAL / "templates").rglob("*.html")):
            text = template.read_text(encoding="utf-8")
            for match in STYLE_ATTR.finditer(text):
                body = re.sub(r"var\(--dk-[a-z0-9-]+,\s*#[0-9a-fA-F]{3,8}\)", "", match.group(1))
                for colour in RAW_COLOUR.findall(body):
                    offenders.append(f"{template.name}: {colour}")
        self.assertEqual(offenders, [])


if __name__ == "__main__":
    unittest.main()
