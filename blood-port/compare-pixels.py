"""Strict screenshot gate: fail missing pairs, mismatched dimensions, or >2% RGB difference."""
from PIL import Image, ImageChops
from pathlib import Path
import sys, json
base=Path(sys.argv[1] if len(sys.argv)>1 else 'blood-port/evidence')
results=[]
import re
def parse_variant(p):
 matches=list(re.finditer(r"-(\d+)-(astro|blood)(?=-|\.png$)",p.name))
 if not matches:return None
 hit=matches[-1]
 return hit.group(2),p.name[:hit.start(2)],p.name[hit.end(2):]
refs=[];candidates=[]
for p in sorted(base.glob('*.png')):
 parsed=parse_variant(p)
 if parsed and parsed[0]=='astro':refs.append(p)
 if parsed and parsed[0]=='blood':candidates.append(p)
def variant(path,kind):
 _,prefix,suffix=parse_variant(path)
 return str(path.parent/(prefix+kind+suffix))
expected={variant(x,'blood')for x in refs}
actual={str(x)for x in candidates}
missing=sorted(expected-actual)
extra=sorted(actual-expected)
for a in refs:
 b=Path(variant(a,'blood'))
 if not b.exists(): continue
 x=Image.open(a).convert('RGB');y=Image.open(b).convert('RGB')
 if x.size!=y.size:
  results.append({'name':a.name,'error':'size mismatch'})
  continue
 diff=ImageChops.difference(x,y)
 # Histogram of the maximum RGB channel counts any nonzero pixel exactly,
 # without allocating a Python tuple per pixel for long full-page captures.
 r,g,bl=diff.split()
 mask=ImageChops.lighter(ImageChops.lighter(r,g),bl)
 mism=sum(mask.histogram()[1:])
 ratio=mism/(x.width*x.height)
 results.append({'name':a.name,'different_pixels':mism,'pixel_ratio':ratio,'size':x.size})
 if mism:diff.save(Path(variant(a,'diff')))
(base/'pixels.json').write_text(json.dumps(results,indent=2))
failed=[x for x in results if x.get('pixel_ratio',1)>0.02]
print(f'{len(results)-len(failed)}/{len(results)} screenshot pairs <= 2%, {sum(r.get("pixel_ratio")==0 for r in results)} pixel-identical')
if missing or extra or failed or not refs:
 print(json.dumps({'missing':missing,'extra':extra,'failed':failed},indent=2))
 sys.exit(1)
