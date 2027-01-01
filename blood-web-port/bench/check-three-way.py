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
if not __debug__: raise RuntimeError('Assertions required')
from lxml import html
import subprocess
from functools import cache

@cache
def timeline(file):
    raw = subprocess.check_output([
        'ffprobe','-v','error','-select_streams','v:0','-show_entries',
        'frame=best_effort_timestamp_time','-of','json',str(file)])
    pts = [float(f['best_effort_timestamp_time']) for f in json.loads(raw)['frames']]
    assert pts
    return {i: pts[i]+max(0, ((pts[i+1] if i+1<len(pts) else pts[i]+.0167)-pts[i])*.2)
            for i in dict.fromkeys([0,1,2,3,4,60,len(pts)//2,len(pts)-2]) if 0<=i<len(pts)}

def inventory(root, x, motion):
    videos, scenes = {}, set()
    for page in root.glob('writing/*/index.html'):
        doc = html.parse(str(page))
        for idx, tag in enumerate(doc.xpath('//video')):
            src, = tag.xpath('@src|source/@src')
            assert src.startswith('/') and '..' not in src.split('/')
            videos[page.parent.name,idx] = src
        for src in doc.xpath('//iframe/@src'):
            if src.partition('#')[0].rstrip('/') == '/writing/kitchen-sink/iframe':
                scenes.add(src.split('#')[1])
    assert videos and scenes
    widths = (1440,390)
    states = dict(wasm='0 6 12',highlight='before after',site='hidden revealed',catalog='0 1 2')
    def exact(rows, keys, expected):
        actual = [tuple(r[k] for k in keys.split()) for r in rows]
        assert len(actual)==len(expected) and set(actual)==expected, (keys,expected-set(actual),set(actual)-expected)
    exact(x['videos'],'slug idx width name',{(*k,w,n) for k in videos for w in widths for n in names})
    exact(x['scenes'],'scene width name',{(s,w,n) for s in scenes for w in widths for n in names})
    article = root/'writing/exploring-blood/index.html'
    article_frames = {(s,t,w,n) for s in states for t in states[s].split() for w in (*widths,320) for n in names} if article.is_file() else set()
    exact(x['articleFrames'],'scene state width name', article_frames)
    working = root/'writing/working-anywhere/index.html'
    exact(x.get('workingAnywhere',[]),'width name',{(w,n) for w in (1440,1024,768,390,320) for n in names} if working.is_file() else set())
    for r in x.get('workingAnywhere',[]):
        assert r['leaves']==26 and r['timelines']==8 and r['cats']==16 and r['keyboard'] and r['click'] and r['reducedMotion']
    exact(motion,'width name',{(w,n) for w in widths for n in names})
    exact(x['loads'],'route repetition name',
          {(r,i,n) for r in ('/','/writing/kitchen-sink/') for i in range(8) for n in names})
    for r in x['articleFrames']:
        assert r['file']=='article-{scene}-{width}-{state}-{name}.png'.format(**r)
    for r in motion:
        assert [f['t'] for f in r['files']]==[0,1000/60,2000/60,50,4000/60,250,500,1000]
        for f in r['files']:
            assert f['file']=='css-home-{}-{}-{}.png'.format(r['width'],round(f['t']*1000),r['name'])
    for kind in ('videos','scenes'):
        for r in x[kind]:
            if kind=='videos':
                src=videos[r['slug'],r['idx']]
                assert r['sourceURL']==f"http://127.0.0.1:{4321+names.index(r['name'])}{src}"
                assert r['src']==src.split('/')[-1]
                times=timeline(root/src[1:])
                frames=list(times)
                prefix='video-{slug}-{idx}-{width}'.format(**r)
            else:
                frames=[0,1,2,3,4,60,120,180,360]
                prefix='scene-{scene}-{width}'.format(**r)
            assert [f['frame'] for f in r['samples']]==frames
            for f in r['samples']:
                if kind=='videos':
                    assert f['requested']==times[f['frame']] and abs(f['currentTime']-f['requested'])<.001
                assert f['file']==f"{prefix}-f{f['frame']}-{r['name']}.png"
                assert digest(evidence/f['file'])==f['sha256']

motion_rows=json.loads((css/'css-motion.json').read_text())
inventory(roots[0], x, motion_rows)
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
for record in x['pages']:
 route = record['route'].encode('utf-8').hex()
 assert record['file'] == f"page-{route}-{record['width']}-{record['name']}.png", record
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
for key,v in groups(motion_rows,['width']).items():
 assert v['astro']['count']>0
 for name in names[1:]:
  a,b=v['astro'],v[name];assert a['count']==b['count']
  for av,bv in zip(a['files'],b['files']):
   assert av['t']==bv['t'];pct,exact=pix(css,av['file'],bv['file']);assert pct<=2,(key,name,pct)
   motion.append({'key':key,'variant':name,'t':av['t'],'diff_pct':pct,'pixel_exact':exact})
out['css']=motion
out['summary']={k:{'pairs':len(v),'pixel_exact':sum(x['pixel_exact'] for x in v),'max_pct':max((x['diff_pct']for x in v),default=0)}for k,v in out.items()}
print(json.dumps(out,indent=2))
