"""Measure compiler invocation + generation with separate fresh cache/DB.
Input prepared upstream source workspace containing bloodsite/ and bloodwebsite/,
and exact pinned compiler. No dependency downloads are measured."""
import os,subprocess,time,json,tempfile,sys
from pathlib import Path
u,site,blood=map(lambda x:Path(x).resolve(),sys.argv[1:4])
out=Path(sys.argv[4]).resolve();out.mkdir(parents=True,exist_ok=False)
original=(u/'workspace.blood').read_bytes()
results=[]
try:
 with tempfile.TemporaryDirectory(prefix='blood-compile-benchmark-') as tmp:
  for variant,member,extra in [('native','bloodsite',''),('blood-web','bloodwebsite',',"pkg/web","pkg/web_build"')]:
   (u/'workspace.blood').write_text('Workspace { members: ["std","pkg/md","pkg/html","pkg/ansi","pkg/yaml","pkg/syntax"'+extra+',"'+member+'"] }\n')
   env=os.environ|{'BLOOD_CACHE_DIR':str(Path(tmp)/f'cache-{variant}')}
   binary=out/f'{variant}-bin';db=Path(tmp)/f'db-{variant}'
   t=time.perf_counter();p=subprocess.run([str(blood),'--db',str(db),'build','-o',str(binary)],cwd=u/member,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True);dt=time.perf_counter()-t
   (out/f'{variant}-compile.log').write_text(p.stdout);assert p.returncode==0,p.stdout
   t=time.perf_counter();q=subprocess.run([str(binary),str(site),str(out/f'{variant}-dist')],capture_output=True);gen=time.perf_counter()-t
   assert q.returncode==0,q.stderr
   results.append(dict(variant=variant,compiler_seconds=dt,generation_seconds=gen,total=dt+gen,cache='fresh distinct temp cache',database='fresh distinct temp database'))
   (out/'compile-benchmark.json').write_text(json.dumps(results,indent=2))
finally:(u/'workspace.blood').write_bytes(original)
