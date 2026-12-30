"""Differential check of independent static outputs on the future-content corpus."""
from pathlib import Path
from lxml import html
import json,sys,xml.etree.ElementTree as ET
cases=json.load(open(Path(__file__).parent/'fixtures/future/future-cases.json'))
A=Path(sys.argv[1]);B=Path(sys.argv[2])
norm=lambda t:' '.join(t.split())
def extract(path):
 doc=html.parse(str(path));p=doc.xpath('//article[contains(concat(" ",normalize-space(@class)," ")," post ")]')[0]
 return {'text':norm(p.text_content()),'headings':[(x.tag,x.get('id'),norm(x.text_content()))for x in p.xpath('.//h1|.//h2|.//h3|.//h4|.//h5|.//h6')],'links':[(x.get('href'),norm(x.text_content()))for x in p.xpath('.//a')],'footnotes':[(x.get('id'),norm(x.text_content()))for x in p.xpath('.//section[contains(@class,"footnotes")]//li')],'code':[(x.getparent().get('data-language'),x.text_content())for x in p.xpath('.//pre/code')],'inline_code':[x.text_content()for x in p.xpath('.//code[not(parent::pre)]')],'tasks':[(x.get('checked')is not None,x.get('disabled')is not None,x.getparent().get('class'))for x in p.xpath('.//input[@type="checkbox"]')],'components':[(x.tag,x.get('class'),x.get('id'))for x in p.xpath('.//table|.//blockquote|.//del|.//ul|.//ol|.//li|.//figure|.//img')],'toc':[(x.get('href'),norm(x.text_content()))for x in doc.xpath('//a[contains(@class,"post-toc-link")]')],'metadata':[(x.get('name'),x.get('content'))for x in doc.xpath('//meta[@name="description"]|//meta[@name="twitter:description"]')]}
res=[]
for c in cases:
 slug='explicit-route' if c['id']=='route-override' else c['id']
 a=A/'writing'/slug/'index.html';b=B/'writing'/slug/'index.html'
 if a.exists() and b.exists():
  x,y=extract(a),extract(b);diff={k:{'reference':x[k],'blood':y[k]}for k in x if x[k]!=y[k]}
 else:diff={} if a.exists()==b.exists() else {'route':{'reference':a.exists(),'blood':b.exists()}}
 res.append({'case':c['id'],'mismatches':diff})
def feed(d):
 return [(i.findtext('title'),i.findtext('link'),i.findtext('pubDate'),i.findtext('description'))for i in ET.parse(d/'rss.xml').findall('.//item')]
paths=lambda d:sorted(str(x.relative_to(d))for x in d.rglob('*.html'))
sites=lambda d:sorted(e.text for e in ET.parse(d/'sitemap-0.xml').iter()if e.tag.endswith('}loc'))
fa,fb=feed(A),feed(B)
out={'cases':res,'matching_cases':sum(not r['mismatches']for r in res),'total_cases':len(res),'route_set_equal':paths(A)==paths(B),'rss_equal':fa==fb,'rss_counts':[len(fa),len(fb)],'sitemap_equal':sites(A)==sites(B)}
print(json.dumps(out,ensure_ascii=False,indent=2))
if '--report-only' not in sys.argv:
 assert out['matching_cases']==len(res) and out['route_set_equal'] and out['rss_equal'] and out['sitemap_equal']
