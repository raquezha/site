import xml.etree.ElementTree as ET
import json, hashlib, sys
from pathlib import Path
from html.parser import HTMLParser

root=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
a=root/'dist'; b=root/'blood-dist'
def html_paths(d):return sorted(str(p.relative_to(d)) for p in d.rglob('*.html'))
def read_rss(d):
    return [(i.findtext('title'),i.findtext('link'),i.findtext('guid'),i.findtext('description'),i.findtext('pubDate')) for i in ET.parse(d/'rss.xml').findall('.//item')]
def sitemap(d):
    return sorted(e.text for e in ET.parse(d/'sitemap-0.xml').iter() if e.tag.endswith('}loc'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assets=[p.relative_to(root/'public') for p in (root/'public').rglob('*') if p.is_file()]
res={'html_route_set_equal':html_paths(a)==html_paths(b),'html_routes':html_paths(a),'rss_items_equal':read_rss(a)==read_rss(b),'rss_item_count':len(read_rss(a)),'sitemap_routes_equal':sitemap(a)==sitemap(b),'asset_byte_matches':sum((b/p).is_file() and sha(b/p)==sha(root/'public'/p) for p in assets),'assets':len(assets)}
print(json.dumps(res,indent=2))
assert res['html_route_set_equal'] and res['rss_items_equal'] and res['sitemap_routes_equal'] and res['asset_byte_matches']==res['assets']
