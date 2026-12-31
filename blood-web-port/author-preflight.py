#!/usr/bin/env python3
"""Local-only authoring preflight. Never deploys, stages, or changes the original draft."""
import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

HERE = Path(__file__).resolve().parent
COPY_PATHS = ('src', 'public', 'media', 'tokens', 'astro.config.mjs', 'package.json',
              'package-lock.json', 'tsconfig.json', 'blood-port', 'blood-web-port')

def require(ok, message):
    if not ok:
        raise ValueError(message)

def run(args, cwd, **kw):
    return subprocess.run([str(x) for x in args], cwd=cwd, check=True, **kw)

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def capture(args, cwd):
    return run(args, cwd, stdout=subprocess.PIPE, text=True).stdout.strip()

def tracked_snapshot(source, work):
    # macOS /tmp is a symlink to /private/tmp; canonicalize the root.
    source=source.resolve(strict=True)
    tracked = run(['git', 'ls-files', '-z', '--', *COPY_PATHS], source,
                  stdout=subprocess.PIPE).stdout.split(b'\0')
    for raw in tracked:
        if not raw:
            continue
        rel = Path(os.fsdecode(raw))
        src = source / rel
        # Snapshot only current tracked/staged files. Untracked/ignored draft media
        # must be explicitly selected via --asset, never sweep the public tree.
        if not src.exists():
            continue
        require(src.is_file() and not src.is_symlink() and src.resolve().is_relative_to(source),
                'Non-regular or escaping tracked source file')
        dst = work / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

def overlay_asset(work, source, target):
    rel = Path(target)
    require(rel.parts and rel.parts[0] == 'public' and len(rel.parts)>1 and
            not rel.is_absolute() and '..' not in rel.parts and
            not any(p.startswith('.') for p in rel.parts), 'Invalid --asset public destination')
    require(source.is_file() and not source.is_symlink(), 'Expected explicit regular asset file')
    dst = work / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, dst)

def identity(tool, work):
    path = shutil.which(tool)
    require(path, f'Missing tool: {tool}')
    p = Path(path).resolve()
    version = subprocess.run([path,'--version'],cwd=work,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    if version.returncode and Path(path).name in ('ld','ld64.lld'):
        version = subprocess.run([path,'-v'],cwd=work,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    require(bool(version.stdout.strip()), f'Unable to determine {tool} identity')
    return {'path':str(p), 'sha256':digest(p), 'version':version.stdout.strip()}

def renderer_key(work):
    pins = dict(line.split('=',1) for line in (work/'blood-web-port/pins.env').read_text().splitlines()
                if line and not line.startswith('#'))
    version = pins['BLOOD_VERSION']
    require(re.fullmatch(r'v\d+\.\d+\.\d+', version), 'Invalid compiler version')
    refs = capture(['git','ls-remote','--tags','https://github.com/anomalyco/blood.git',
                    f'refs/tags/{version}', f'refs/tags/{version}^{{}}'], work)
    rows = dict(line.split()[::-1] for line in refs.splitlines())
    source_commit = rows.get(f'refs/tags/{version}^{{}}',rows.get(f'refs/tags/{version}'))
    require(source_commit and re.fullmatch('[0-9a-f]{40}',source_commit), 'Cannot resolve compiler tag')
    compiler = identity(os.environ.get('BLOOD','blood'),work)
    require(f'blood {version[1:]} ' in compiler['version'], 'Wrong Blood compiler version')
    clang = identity(os.environ.get('BLOOD_CC','clang'),work)
    files = sorted([*work.glob('blood-port/*.blood'),*work.glob('blood-web-port/*.blood'),
                    *(work/'blood-web-port'/name for name in
                      ('pins.env','read-pins.sh','compile.sh','check-shared.py'))])
    # Time-efficient cache: only executable builds (never private content).
    # Hash the compiler-distributed standard store when present. The source
    # tag is resolved on every invocation; renderer never uses moving dev.
    store = Path(compiler['path']).parent/'std-store'
    toolchain = {str(p.relative_to(store)):digest(p) for p in sorted(store.rglob('*')) if p.is_file()} if store.is_dir() else {}
    linkers = {}
    for name in ('ld','ld.lld','ld64.lld'):
        if shutil.which(name):
            linkers[name]=identity(name,work)
    data={'schema':1,'platform':platform.platform(),'machine':platform.machine(),
          'compiler':compiler,'clang':clang,'linkers':linkers,'std_store':toolchain,
          'source_commit':source_commit,'pins':pins,
          'inputs':{str(p.relative_to(work)):digest(p) for p in files},
          'env':{k:v for k,v in os.environ.items() if k.startswith('BLOOD_') or k in
                 ('PATH','CC','CFLAGS','LDFLAGS','LIBRARY_PATH','LD_LIBRARY_PATH','DYLD_LIBRARY_PATH','SDKROOT','MACOSX_DEPLOYMENT_TARGET','CPATH')}}
    key = hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()
    return key, source_commit

def generator(work, cache, no_cache):
    key, commit = renderer_key(work)
    entry=cache/key
    if not no_cache:
        cache.mkdir(mode=0o700,parents=True,exist_ok=True)
        for directory in (cache,entry):
            if directory.exists() or directory.is_symlink():
                require(directory.is_dir() and not directory.is_symlink() and
                        directory.stat().st_uid==os.geteuid() and not directory.stat().st_mode & 0o022,
                        'Unsafe generator cache directory; use a private user-owned path')
    binary=entry/'generator'
    checksum=entry/'sha256'
    dst=work/'blood-web-generator'
    if not no_cache and binary.is_file() and checksum.is_file() and not binary.is_symlink() and not checksum.is_symlink() and digest(binary)==checksum.read_text().strip():
        shutil.copy2(binary,dst)
        print(f'Generator cache hit ({key[:12]}, compiler source {commit[:12]})',flush=True)
        return dst
    print(f'Generator cache miss ({key[:12]}, compiler source {commit[:12]})',flush=True)
    out=run(['bash',work/'blood-web-port/compile.sh','web',dst],work,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True).stdout
    require(f'Blood source ' in out and commit in out, 'Compiler source moved while building; retry')
    if not no_cache:
        entry.mkdir(mode=0o700,parents=True,exist_ok=True)
        require(not entry.is_symlink(), 'Unsafe cache entry')
        with tempfile.TemporaryDirectory(dir=entry) as tmp:
            p=Path(tmp)
            shutil.copy2(dst,p/'generator')
            (p/'sha256').write_text(digest(p/'generator')+'\n')
            os.replace(p/'generator',binary)
            os.replace(p/'sha256',checksum)
    return dst

# YAML parser is the same installed dependency used by release-manifest.mjs.
PUBLISH = r"""
import fs from 'node:fs';
import path from 'node:path';
import {parseDocument} from 'yaml';
const [input,writing,slug]=process.argv.slice(1);
const text=fs.readFileSync(input,'utf8').replace(/^\uFEFF/,'');
const m=text.match(/^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/);
if(!m)throw Error('Missing frontmatter');
const d=parseDocument(m[1],{uniqueKeys:true});
if(d.errors.length)throw Error('Invalid frontmatter');
const route=d.get('routeOverride');
if(route!==undefined && route!==null &&
   (typeof route!=='string' || route.replace(/^\/writing\//,'').replace(/\/$/,'')!==slug))
  throw Error('Draft routeOverride does not match chosen slug');
// An edited article may be stored under a different file name and routeOverride.
// Replace the original *scratch* article rather than create a duplicate route.
const matches=[];
function scan(dir){
  for(const item of fs.readdirSync(dir,{withFileTypes:true})){
    const p=path.join(dir,item.name);
    if(item.isDirectory()){scan(p);continue;}
    if(!item.isFile()||!item.name.endsWith('.md'))continue;
    const old=fs.readFileSync(p,'utf8').match(/^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/);
    if(!old)continue;
    const meta=parseDocument(old[1],{uniqueKeys:true});
    if(meta.errors.length)throw Error('Invalid existing Markdown frontmatter');
    const override=meta.get('routeOverride');
    const oldSlug=override ? override.replace(/^\/writing\//,'').replace(/\/$/,'') : item.name.replace(/\.md$/,'').replaceAll('_','-');
    if(oldSlug===slug)matches.push(p);
  }
}
scan(writing);
if(matches.length>1)throw Error('Duplicate existing source route');
const out=matches[0]??path.join(writing, slug+'.md');
if(!matches.length&&fs.existsSync(out))throw Error('Selected slug collides with a different source file');
d.set('status','published'); d.set('draft',false);
d.set('routeOverride','/writing/'+slug);
fs.writeFileSync(out,'---\n'+d.toString()+'---\n'+text.slice(m[0].length));
"""

class References(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids=set();self.refs=[];self.interactive=False
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if a.get('id'):
            self.ids.add(a['id'])
        for k in ('src','href','poster'):
            if a.get(k) and (k!='href' or tag in ('a','link','use','image')):
                self.refs.append(a[k])
        if tag in ('iframe','video') or 'data-motion' in a:
            self.interactive=True

def verify_refs(dist, route):
    file=dist/route.lstrip('/')/'index.html'
    require(file.is_file(),'Selected article missing from built output')
    p=References();p.feed(file.read_text())
    for ref in p.refs:
        u=urlsplit(urljoin('https://raquezha.net'+route,ref))
        if u.scheme not in ('http','https') or u.netloc!='raquezha.net':
            continue
        rel=Path(unquote(u.path).lstrip('/'))
        require('..' not in rel.parts,'Unsafe local asset path')
        target=dist/rel
        if target.is_dir():
            target=target/'index.html'
        require(target.is_file(),f'Missing local link/asset: {u.path}')
        if u.fragment and target==file:
            require(unquote(u.fragment) in p.ids, f'Missing local anchor: {u.fragment}')
    return p

def strict_colors(work, slug, check_sink):
    # Reuse the exact release checker; select the requested route using tiny
    # roots containing only selected HTML files (not a new color algorithm).
    for engine,source in [('astro','dist'),('web','web-dist')]:
        for route in ([slug,'kitchen-sink'] if check_sink and slug!='kitchen-sink' else [slug]):
            src=work/source/'writing'/route/'index.html'
            require(src.is_file(),f'Expected route missing: {route}')
            dst=work/'color-scope'/engine/'writing'/route/'index.html'
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(src,dst)
    check=work/'blood-port/check-code-colors.py'
    args=[sys.executable,check,work/'color-scope/astro',work/'color-scope/web']
    report=json.loads(capture([*args,'--report-only'],work))
    failures=[r for r in report if not r['same_text'] or r['language']!=r['candidate_language'] or r['nonspace_inline_color_mismatches']]
    if failures:
        print(json.dumps(failures,indent=2),file=sys.stderr)
    require(not failures,'Code text/language/color mismatch: fix renderer or content before review')
    run(args,work,stdout=subprocess.DEVNULL)
    print(f'Code-color parity: {len(report)} code blocks, zero differences.',flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('slug',help='Target /writing/<slug>/; no spaces or path separators.')
    p.add_argument('draft',type=Path,help='Explicit source Markdown, including external private draft.')
    p.add_argument('--checkout',type=Path,default=HERE.parent,help='Root of the exact source/renderer checkout under review.')
    p.add_argument('--asset',nargs=2,action='append',default=[],metavar=('LOCAL_FILE','public/RELATIVE_FILE'),help='Explicitly overlay one untracked draft asset only in scratch.')
    p.add_argument('--component',action='append',default=[],metavar='ID',help='Require this reusable figure/component ID in article and Kitchen Sink; verify both.')
    p.add_argument('--visual',action='store_true',help='Run browser layout/fixture checks also for an otherwise plain article.')
    p.add_argument('--fixture',action='append',default=[],metavar='TRACKED_FILE.mjs#EXPORT',help='Existing deterministic release fixture with signature (page,width,name,out,url). Required for interactive figures.')
    p.add_argument('--cache-dir',type=Path,default=Path(os.environ.get('XDG_CACHE_HOME',str(Path.home()/'.cache')))/'raquezha-site/authoring-generator')
    p.add_argument('--no-cache',action='store_true',help='Always compile fresh and do not write persistent cache.')
    a=p.parse_args()
    require(re.fullmatch(r'[a-z0-9][a-z0-9-]*',a.slug) and a.slug!='kitchen-sink','Unsafe or reserved slug')
    require(all(re.fullmatch(r'[a-zA-Z][a-zA-Z0-9_.:-]*',i) for i in a.component),'Invalid component ID')
    source=a.checkout.resolve(strict=True);draft=a.draft.resolve(strict=True)
    require(draft.is_file() and draft.suffix=='.md','Supply explicit Markdown draft')
    start=time.monotonic()
    print('Local authoring preflight only. No deployment, staged files, or original draft changes.',flush=True)
    require(capture(['node','--version'],source).startswith('v24.'),'Use Node 24, matching CI.')
    with tempfile.TemporaryDirectory(prefix='site-author-preflight-') as tmp:
        work=Path(tmp)
        tracked_snapshot(source,work)
        for f,target in a.asset:
            overlay_asset(work,Path(f).expanduser().resolve(strict=True),target)
        env=dict(os.environ,ASTRO_TELEMETRY_DISABLED='1')
        run(['npm','ci','--no-audit','--no-fund'],work,env=env,stdout=subprocess.DEVNULL)
        dst=work/'src/content/writing'
        run(['node','--input-type=module','-e',PUBLISH,str(draft),str(dst),a.slug],work)
        binary=generator(work,a.cache_dir.expanduser().absolute(),a.no_cache)
        run(['npm','run','build'],work,env=env,stdout=subprocess.DEVNULL)
        run([binary,work,work/'web-dist'],work,stdout=subprocess.DEVNULL)
        route='/writing/'+a.slug+'/'
        strict_colors(work,a.slug,bool(a.component))
        for engine in ('dist','web-dist'):
            article=verify_refs(work/engine,route)
            if a.component:
                sink=verify_refs(work/engine,'/writing/kitchen-sink/')
                require(all(i in article.ids and i in sink.ids for i in a.component),'Reusable visual missing in article or Kitchen Sink')
        print('Selected local assets/links and anchors: passed.',flush=True)
        run([sys.executable,work/'blood-web-port/check-production.py',work/'web-dist'],work)
        # Detect inline interaction from source/HTML; global site scripts do
        # not trigger this requirement. A screenshot alone is not a test of animation.
        raw=draft.read_text()
        interactive=article.interactive or re.search(r'<script\b|@keyframes\b|\son[a-z]+\s*=',raw,re.I)
        visual=a.visual or a.component or a.fixture or interactive or re.search(r'<(?:figure|svg|img)\b|!\[',raw,re.I)
        require(not interactive or a.fixture,'Interactive draft requires a tracked deterministic release fixture (--fixture path#export)')
        if visual:
            run(['bash',work/'blood-port/fetch-font-fixture.sh'],work,stdout=subprocess.DEVNULL)
            shutil.copy2(HERE/'author-preflight-browser.mjs',work/'blood-web-port/author-preflight-browser.mjs')
            run(['node',work/'blood-web-port/author-preflight-browser.mjs',a.slug,
                 json.dumps(a.component),json.dumps(a.fixture)],work)
        print(f'LOCAL PREFLIGHT PASSED ({time.monotonic()-start:.2f}s). Full protected release gate still mandatory.',flush=True)

if __name__=='__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as e:
        print('Preflight failed:',str(e),file=sys.stderr)
        sys.exit(1)
