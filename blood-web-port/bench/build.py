"""Interleaved repeatable warm-toolchain builds to fresh output directories; excludes installation and Blood compilation."""
import os,sys,subprocess,time,json,statistics,resource,shutil,random,gzip
from pathlib import Path
site=Path(sys.argv[1]).resolve(); native=Path(sys.argv[2]).resolve(); web=Path(sys.argv[3]).resolve()
out=Path(sys.argv[4]).resolve();out.mkdir(parents=True,exist_ok=True)
runs=[];env=os.environ|{'ASTRO_TELEMETRY_DISABLED':'1'}
# Each run is executed in a fresh Python subprocess so RUSAGE_CHILDREN peak is per run.
helper='''import subprocess,resource,time,json,sys
t=time.perf_counter();r=subprocess.run(sys.argv[1:],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True);dt=time.perf_counter()-t
print(json.dumps(dict(seconds=dt,peak_child_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,returncode=r.returncode,stderr=r.stderr[-500:])))
'''
rng=random.Random(20261228)
for i in range(8):
    order=['astro','native','blood-web'];rng.shuffle(order)
    for name in order:
        d=out/f'{name}-{i}'
        if d.exists(): raise SystemExit(f'refusing existing {d}')
        if name=='astro':
            cmd=['node',str(site/'node_modules/astro/bin/astro.mjs'),'build','--outDir',str(d)]
        else:cmd=[str(native if name=='native' else web),str(site),str(d)]
        x=json.loads(subprocess.check_output([sys.executable,'-c',helper,*cmd],cwd=site,env=env,text=True));x.update(variant=name,repetition=i)
        if x['returncode']!=0: raise RuntimeError(x)
        files=[p for p in d.rglob('*') if p.is_file()]
        x['total_bytes']=sum(p.stat().st_size for p in files);x['files']=len(files)
        x['html_bytes']=sum(p.stat().st_size for p in files if p.suffix=='.html')
        x['stored_js_bytes']=sum(p.stat().st_size for p in files if p.suffix=='.js')
        x['stored_wasm_bytes']=sum(p.stat().st_size for p in files if p.suffix=='.wasm')
        print(json.dumps(x),flush=True);runs.append(x)
        shutil.rmtree(d)
summary={}
for name in ['astro','native','blood-web']:
    vals=[r for r in runs if r['variant']==name and r['repetition']>0]
    summary[name]={k:{'median':statistics.median(r[k] for r in vals),'min':min(r[k]for r in vals),'max':max(r[k]for r in vals)}for k in ['seconds','peak_child_rss_kib','total_bytes','files','html_bytes','stored_js_bytes','stored_wasm_bytes']}
(out/'results.json').write_text(json.dumps({'runs':runs,'summary':summary,'method':'8 interleaved runs; first warm-up excluded; median of seven, peak RSS of largest child reported by OS; install and compiler excluded'},indent=2))
