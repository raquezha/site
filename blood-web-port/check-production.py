"""Verify the static deployment artifact and domain."""
from pathlib import Path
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
