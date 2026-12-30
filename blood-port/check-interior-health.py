import json,sys
from pathlib import Path
m=json.loads(Path(sys.argv[1]).read_text())
groups={}
for x in m:
 key=(x.get('slug',x.get('scene')),x['width'])
 groups.setdefault(key,{})[x['variant']]=x
errors=[]
for k,pair in groups.items():
 if set(pair)!={'astro','blood'}: errors.append((k,'missing variant'));continue
 a,b=pair['astro'],pair['blood']
 for x in [a,b]:
  if x['errors']:errors.append((k,x['variant'],'page errors'))
  h=x.get('health')
  if h:
   if h['missingImages'] or h['overflow']:errors.append((k,x['variant'],'missing images or overflow'))
   if any(v['error'] or v['ready']<2 or not v['width'] for v in h['videos']):errors.append((k,x['variant'],'video readiness'))
   if any(not f['svg'] or f['height']<=0 for f in h['frames']):errors.append((k,x['variant'],'iframe not rendered'))
 if a.get('health')!=b.get('health') or a.get('widget')!=b.get('widget'):errors.append((k,'media or widget mismatch'))
 if a.get('svg')!=b.get('svg'):errors.append((k,'scene mismatch'))
print(f'{len(groups)} paired component/interior checks, {len(errors)} discrepancies')
if errors: print(json.dumps(errors,indent=2));sys.exit(1)
