"""Verify the static deployment artifact and domain."""
from pathlib import Path
from html.parser import HTMLParser
import sys
import xml.etree.ElementTree as ET

dist = Path(sys.argv[1])
assert (dist / "CNAME").read_text().strip() == "raquezha.net"
for path in ("index.html", "404.html", "rss.xml", "sitemap-index.xml", "sitemap-0.xml", "robots.txt", "site.css"):
    assert (dist / path).is_file(), f"Missing {path}"
routes = {x.text for x in ET.parse(dist / "sitemap-0.xml").iter() if x.tag.endswith("}loc")}
assert "https://raquezha.net/" in routes
for route in routes:
    rel = route.removeprefix("https://raquezha.net/").strip("/")
    assert (dist / rel / "index.html").is_file(), route
print(f"Production artifact verified: {len(routes)} sitemap routes and CNAME.")

# Canonical homepage article URLs must not incur a directory redirect.
class HomeLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.writing = []
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href", "")
            if href.startswith("/writing/"):
                self.writing.append(href)
home = HomeLinks()
home.feed((dist / "index.html").read_text())
assert home.writing, "Missing homepage article links"
assert set("https://raquezha.net" + link for link in home.writing) == routes - {"https://raquezha.net/"}, home.writing
assert all(link.endswith("/") for link in home.writing), home.writing
print("Homepage article links match canonical sitemap routes; no slash redirects.")

# Deterministic browser payload guard on the exact deployment artifact.
import runpy
import json
payload = runpy.run_path(str(Path(__file__).with_name('check-payload.py')))
payload['check'](dist, json.loads(Path(__file__).with_name('payload-budget.json').read_text()))
print('Browser payload budgets and intended WASM demos verified.')
