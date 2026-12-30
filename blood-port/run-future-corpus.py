"""Run synthetic positive, negative, seeded and syntax-gate self-tests in disposable copy."""
from pathlib import Path
import shutil,subprocess,tempfile,json,sys,os,re
root=Path(__file__).resolve().parent.parent
port=root/'blood-port'; exe=Path(sys.argv[1]).resolve();evidence=Path(sys.argv[2]).resolve()
evidence.mkdir(parents=True,exist_ok=True)
env=os.environ.copy();env['ASTRO_TELEMETRY_DISABLED']='1'
def run(cmd,cwd,log=None,allow_failure=False):
 p=subprocess.run([str(x)for x in cmd],cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=120)
 if log: Path(log).write_bytes(p.stdout)
 if p.returncode and not allow_failure:raise RuntimeError(p.stdout.decode(errors='replace')[-3000:])
 return p
def make_case(c,path):
 data={'title':c.get('title',c['id']),'status':c.get('status','published')}
 if not c.get('omit_date'):data['date']=c.get('date','2026-12-28')
 for k in ['created','section','format','shortTitle','description','routeOverride','draft']:
  if k in c:data[k]=c[k]
 t='---\n'+''.join(f'{k}: {json.dumps(v,ensure_ascii=False)}\n'for k,v in data.items())+'---\n'+c['body']+'\n'
 if c.get('crlf'):t=t.replace('\n','\r\n')
 path.write_bytes(t.encode())
with tempfile.TemporaryDirectory(prefix='blood-future-corpus-') as temp:
 t=Path(temp)
 for name in ['src','public','package.json','package-lock.json','astro.config.mjs','tsconfig.json']:
  p=root/name
  if p.is_dir():shutil.copytree(p,t/name)
  else:shutil.copy2(p,t/name)
 (t/'node_modules').symlink_to(root/'node_modules',target_is_directory=True)
 (t/'blood-port').mkdir();shutil.copytree(port/'templates',t/'blood-port/templates')
 if (root/'blood-web-port/navigation.html').is_file():
  (t/'blood-web-port').mkdir();shutil.copy2(root/'blood-web-port/navigation.html',t/'blood-web-port/navigation.html')
 content=t/'src/content/writing'
 # Start with the user's current source, not a fixed route list.
 cases=json.loads((port/'fixtures/future/future-cases.json').read_text())
 for c in cases:
  f=content/(c['id']+'.md')
  if f.exists():raise RuntimeError('Synthetic fixture conflicts with current content: '+c['id'])
  make_case(c,f)
 run([sys.executable,port/'generate-seeded-corpus.py',content],t)
 astro=t/'node_modules/.bin/astro'
 run([astro,'build'],t,evidence/'future-astro.log')
 out=t/'blood-positive'
 run([exe,t,out],t,evidence/'future-blood.log')
 run([sys.executable,port/'check-future-content.py',t/'dist',out],t,evidence/'future-content.json')
 run([sys.executable,port/'check-seeded-content.py',t/'dist',out],t,evidence/'seeded-content.json')
 # Deliberately unsafe metadata can never produce output.
 for c in cases:(content/(c['id']+'.md')).unlink()
 for f in content.glob('seeded-future-*.md'):f.unlink()
 results=[]
 for case in json.loads((port/'fixtures/future/negative-cases.json').read_text()):
  for f in case['records']:
   path=content/f['name']
   if path.exists():raise RuntimeError('Negative fixture collision '+f['name'])
   path.write_text(f['text'])
  ref=run([astro,'build'],t,evidence/(case['id']+'-astro.log'),allow_failure=True)
  dest=t/('negative-'+case['id'])
  b=run([exe,t,dest],t,evidence/(case['id']+'-blood.log'),allow_failure=True)
  files=[p for p in dest.rglob('*')if p.is_file()]
  results.append({'case':case['id'],'astro_exit':ref.returncode,'blood_exit':b.returncode,'output_files':len(files)})
  assert b.returncode!=0 and not files,case['id']
  if case.get('bloodPolicy')!='reject-even-if-astro-accepts':assert ref.returncode!=0,case['id']
  for f in case['records']:(content/f['name']).unlink()
 # Direct binary (not only wrapper script) must reject a stale build directory.
 stale=t/'stale';stale.mkdir();sentinel=stale/'sentinel.txt';sentinel.write_text('untouched')
 proc=run([exe,t,stale],t,evidence/'stale-output.log',allow_failure=True)
 assert proc.returncode!=0 and list(stale.iterdir())==[sentinel] and sentinel.read_text()=='untouched'
 (evidence/'negative-results.json').write_text(json.dumps(results,indent=2))
 # Verify the Blood reference grammar matches the native highlighter, then prove
 # the strict syntax gate still catches an injected non-whitespace color difference.
 fixture=content/'future-syntax-corpus.md'
 if fixture.exists():raise RuntimeError('Synthetic syntax file collision')
 shutil.copy2(port/'fixtures/future/syntax-corpus.md',fixture)
 run([astro,'build'],t,evidence/'syntax-astro.log')
 syntax=t/'blood-syntax'
 run([exe,t,syntax],t,evidence/'syntax-blood.log')
 # Capture JSON without traceback by using explicit report-only mode.
 check=run([sys.executable,port/'check-code-colors.py',t/'dist',syntax,'--report-only'],t,evidence/'syntax-colors.json')
 records=json.loads(check.stdout)
 mismatches=[x for x in records if not x['same_text'] or x['language']!=x['candidate_language'] or x['nonspace_inline_color_mismatches']]
 assert not mismatches,mismatches
 run([sys.executable,port/'check-code-colors.py',t/'dist',syntax],t,evidence/'syntax-strict-gate.log')
 # Tamper only with one Blood block in the disposable candidate, never the source.
 target=syntax/'writing/future-syntax-corpus/index.html'
 original=target.read_text()
 block=re.search(r'<pre[^>]*data-language="blood"[^>]*>.*?</pre>',original,re.S)
 assert block is not None
 changed,n=re.subn(r'(<span style="color:)#[0-9A-Fa-f]{6}(">)',r'\1#FF00FF\2',block.group(),count=1)
 assert n==1 and changed!=block.group()
 try:
  target.write_text(original[:block.start()]+changed+original[block.end():])
  injected=run([sys.executable,port/'check-code-colors.py',t/'dist',syntax,'--report-only'],t,evidence/'syntax-injected-colors.json')
  mismatches=[x for x in json.loads(injected.stdout) if not x['same_text'] or x['language']!=x['candidate_language'] or x['nonspace_inline_color_mismatches']]
  assert len(mismatches)==1 and mismatches[0]['route']=='future-syntax-corpus' and mismatches[0]['language']=='blood' and mismatches[0]['candidate_language']=='blood' and mismatches[0]['same_text'] and mismatches[0]['nonspace_inline_color_mismatches']>0,mismatches
  fail=run([sys.executable,port/'check-code-colors.py',t/'dist',syntax],t,evidence/'syntax-injected-strict-gate.log',allow_failure=True)
  assert fail.returncode!=0
 finally:target.write_text(original)
 print('30 named + 64 seeded fixtures, 11 fail-closed negatives, stale output guard, exact syntax parity, and injected color mismatch detection: passed.')
