"""Fail missing routes and browser errors, layout/heading/link drift and broken images."""
import json,sys
from pathlib import Path
from collections import Counter
p=Path(sys.argv[1])
m=json.loads(p.read_text())
groups={}
for x in m:groups.setdefault((x['route'],x['width']),{})[x['variant']]=x
errors=[]
for key,pair in groups.items():
 if set(pair)!={'astro','blood'}:errors.append((key,'missing variant'));continue
 a,b=pair['astro'],pair['blood']
 if a['status']!=b['status']:errors.append((key,'HTTP status'))
 for x in [a,b]:
  if x['errors'] or x['overflow']:errors.append((key,x['variant'],'page errors or overflow'))
  if not any(f['family']=='Inter' and f['status']=='loaded'for f in x['fonts']):errors.append((key,x['variant'],'Inter did not load'))
 for field in ['headings','links','scrollHeight','footnotes','code','copy']:
  if a[field]!=b[field]:errors.append((key,field))
print(f'{len(groups)} route-width pairs; {len(errors)} discrepancies')
if errors: print(json.dumps(errors,ensure_ascii=False,indent=2));sys.exit(1)
