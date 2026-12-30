"""Fail-closed three-way output, screenshot, media and animation parity checks."""
import sys,json,collections,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image,ImageChops
site=Path(sys.argv[1]);evidence=Path(sys.argv[2]);css=Path(sys.argv[3])
roots=[site/'dist',site/'blood-dist',site/'web-dist']
names=['astro','native','blood-web']
def paths(d):return sorted(str(p.relative_to(d))for p in d.rglob('*.html'))
def rss(d):return [(i.findtext('title'),i.findtext('link'),i.findtext('guid'),i.findtext('description'),i.findtext('pubDate'))for i in ET.parse(d/'rss.xml').findall('.//item')]
def sitemap(d):return sorted(x.text for x in ET.parse(d/'sitemap-0.xml').iter()if x.tag.endswith('}loc'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for d in roots[1:]:
 assert paths(d)==paths(roots[0]) and rss(d)==rss(roots[0]) and sitemap(d)==sitemap(roots[0])
 for f in (site/'public').rglob('*'):
  if f.is_file():assert digest(d/f.relative_to(site/'public'))==digest(f)
def pix(base,a,b):
 a=Image.open(base/a).convert('RGB');b=Image.open(base/b).convert('RGB')
 assert a.size==b.size,(a.size,b.size)
 d=ImageChops.difference(a,b);r,g,bl=d.split();m=ImageChops.lighter(ImageChops.lighter(r,g),bl)
 hist=m.histogram();return (100*sum(hist[9:])/(a.width*a.height),sum(hist[1:])==0)
def groups(vals,fields):
 g=collections.defaultdict(dict)
 for item in vals:
  assert 'error' not in item,item
  key=tuple(item[k]for k in fields);assert item['name'] not in g[key];g[key][item['name']]=item
 for key,v in g.items():assert set(v)==set(names),(key,v.keys())
 return g
x=json.loads((evidence/'browser-results.json').read_text())
out={}
# Existing interleaved fresh-context loads: fail on missing trials, runtime scripts,
# and sustained severe timing regressions relative to the same-run Astro control.
# The additive tolerance avoids a false failure on tiny/noisy loopback timings.
from statistics import median
for route, resource_cap, html_cap, js_cap, transfer_cap in (
    ('/', 10, 28000, 2048, 100000),
    ('/writing/kitchen-sink/', 52, 80000, 9000, 2600000),
):
    runs={n:[r for r in x['loads'] if r['route']==route and r['name']==n] for n in names}
    for n, values in runs.items():
        assert len(values)==8 and {r['repetition'] for r in values}==set(range(8)), (route,n)
        assert all(not r['errors'] and r['fcp_ms'] is not None and r['load_ms']>0 for r in values), (route,n)
    for r in runs['blood-web']:
        assert not r['script_resources'] and r['resource_count']<=resource_cap, (route,r)
        assert r['html_transfer_bytes']<=html_cap and r['inline_script_bytes']<=js_cap, (route,r)
        assert r['resource_transfer_bytes']<=transfer_cap, (route,r)
    for metric in ('fcp_ms','load_ms'):
        a=median(r[metric] for r in runs['astro'])
        b=median(r[metric] for r in runs['blood-web'])
        assert b<=max(a*2,a+500), (route,metric,a,b)
pages=[]
for key,v in groups(x['pages'],['route','width']).items():
 for name in names[1:]:
  a,b=v['astro'],v[name]
  for f in ('height','headings','links','overflow','status','inter'):assert a[f]==b[f],(key,name,f)
  assert not b['overflow'] and b['inter'] and not b['errors'] and all(i[1]for i in b['images']), (key,name)
  pct,exact=pix(evidence,a['file'],b['file']);assert pct<=2,(key,name,pct);pages.append({'key':key,'variant':name,'diff_pct':pct,'pixel_exact':exact})
# HTML copied from public/ is an asset, not a generated page route.
# Public assets are already checked byte-for-byte above; embedded scenes
# have their own exact state coverage below. Require every generated page
# at every width, not only the aggregate count.
public_html=set(paths(site/'public'))
generated_html=set(paths(roots[0]))-public_html
def route_for_html(file):
 return '/'+file.removesuffix('index.html') if file.endswith('/index.html') or file=='index.html' else '/'+file
expected={(route_for_html(f),w) for f in generated_html for w in (1440,390,320)}
observed=[(r.split('#',1)[0],w) for r,w in groups(x['pages'],['route','width'])]
assert len(observed)==len(set(observed)),observed
assert set(observed)==expected,{'missing':sorted(expected-set(observed)),'unexpected':sorted(set(observed)-expected)}
assert len(pages)==len(expected)*2,len(pages)
out['pages']=pages
for kind,fields in [('videos',['slug','idx','width']),('scenes',['scene','width'])]:
 samples=[]
 for key,v in groups(x[kind],fields).items():
  for n in names[1:]:
   a,b=v['astro'],v[n]
   assert len(a['samples'])==len(b['samples'])>0
   if kind=='videos':
    assert all(v[n]['playback']['advanced'] and v[n]['playback']['paused'] and not v[n]['playback']['error'] for n in names),key
   else:assert all(v[n]['callbacks']>0 and v[n]['distinctFrames']>1 for n in names),key
   for av,bv in zip(a['samples'],b['samples']):
    assert av['frame']==bv['frame'];pct,exact=pix(evidence,av['file'],bv['file']);assert pct<=2,(key,n,pct)
    samples.append({'key':key,'variant':n,'frame':av['frame'],'diff_pct':pct,'pixel_exact':exact})
 out[kind]=samples
article_frames=[]
for key,v in groups(x.get('articleFrames',[]),['scene','state','width']).items():
 for n in names[1:]:
  a,b=v['astro'],v[n]
  assert a['observed']==b['observed'],(key,n,a['observed'],b['observed'])
  pct,exact=pix(evidence,a['file'],b['file']);assert pct<=2,(key,n,pct)
  article_frames.append({'key':key,'variant':n,'diff_pct':pct,'pixel_exact':exact})
if (roots[0]/'writing/exploring-blood/index.html').is_file():assert len(article_frames)==10*3*2,len(article_frames)
out['articleFrames']=article_frames
motion=[]
for key,v in groups(json.loads((css/'css-motion.json').read_text()),['width']).items():
 assert v['astro']['count']>0
 for name in names[1:]:
  a,b=v['astro'],v[name];assert a['count']==b['count']
  for av,bv in zip(a['files'],b['files']):
   assert av['t']==bv['t'];pct,exact=pix(css,av['file'],bv['file']);assert pct<=2,(key,name,pct)
   motion.append({'key':key,'variant':name,'t':av['t'],'diff_pct':pct,'pixel_exact':exact})
out['css']=motion
out['summary']={k:{'pairs':len(v),'pixel_exact':sum(x['pixel_exact'] for x in v),'max_pct':max((x['diff_pct']for x in v),default=0)}for k,v in out.items()}
print(json.dumps(out,indent=2))
