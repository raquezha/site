from pathlib import Path
from lxml import html
import json,sys
A=Path(sys.argv[1])/'writing';B=Path(sys.argv[2])/'writing'
n=lambda s:' '.join(s.split())
def ext(p):
 d=html.parse(str(p));a=d.xpath('//article[contains(@class,"post")]')[0]
 return {'text':n(a.text_content()),'headings':[(x.get('id'),n(x.text_content()))for x in a.xpath('.//h2|.//h3')],'links':[(x.get('href'),n(x.text_content()))for x in a.xpath('.//a')],'code':[x.text_content()for x in a.xpath('.//pre/code')],'checks':[(x.get('disabled'),x.get('checked'))for x in a.xpath('.//input')]}
res=[]
for f in sorted(A.glob('seeded-future-*/index.html')):
 path=B/f.relative_to(A)
 if not path.is_file():res.append({'case':f.parent.name,'mismatches':['missing page']});continue
 a,b=ext(f),ext(path);res.append({'case':f.parent.name,'mismatches':[k for k in a if a[k]!=b[k]]})
print(json.dumps({'seed':20261228,'matched':sum(not x['mismatches']for x in res),'total':len(res),'cases':res},ensure_ascii=False,indent=2))
assert len(res)==64 and not any(x['mismatches']for x in res)
