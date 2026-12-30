"""Budget deployed browser code, not the size of the site's media library."""
import base64
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys

NORMAL = re.compile(r'(?:index\.html|404\.html|writing/[a-z0-9-]+/index\.html)')
SAFE = re.compile(r'(?:[a-zA-Z0-9_-]+/)*[a-zA-Z0-9_.-]+\.html')
WASM = re.compile(r'WebAssembly|AGFzbQ|\.wasm\b|application/wasm', re.I)

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.scripts, self.external, self.active = [], [], None
        self.references = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'script':
            if self.active is not None:
                raise ValueError('nested script')
            self.active = ''
            if 'src' in attrs:
                self.external.append(attrs['src'])
        self.references.extend(v for k,v in attrs.items() if v and (k in ('src','srcdoc','data') or (tag == 'link' and k == 'href') or k.startswith('on')))
    def handle_data(self, data):
        if self.active is not None:
            self.active += data
    def handle_endtag(self, tag):
        if tag == 'script':
            if self.active is None:
                raise ValueError('unexpected closing script')
            self.scripts.append(self.active)
            self.active = None

def require(condition, message):
    if not condition:
        raise ValueError(message)

def check(dist, config):
    required = {'routes','new_article','assets','wasm_demos','wasm_bytes','wasm_sha256'}
    require(set(config)==required,'invalid budget keys')
    routes = config['routes']
    require(isinstance(routes,dict) and all(SAFE.fullmatch(p) and '..' not in p.split('/') for p in routes),'invalid route config')
    require(set(('index.html','404.html','writing/kitchen-sink/iframe/index.html')) <= set(routes),'missing core route budget')
    for label, limits in [*routes.items(), ('new_article', config['new_article'])]:
        require(set(limits)=={'html','inline_js'} and all(type(n) is int and 0<n<=1048576 for n in limits.values()),f'invalid limits {label}')
    require(set(config['assets'])=={'site.css','iframe-scenes.js'},'invalid asset config')
    require(all(type(n) is int and 0<n<=1048576 for n in config['assets'].values()),'invalid asset limit')
    demos = set(config['wasm_demos'])
    require(demos=={'images/blood/Kinsena.html','images/blood/blood-live-demo.html'},'invalid demo allowlist')
    require(type(config['wasm_bytes']) is int and config['wasm_bytes']>0 and re.fullmatch('[0-9a-f]{64}', config['wasm_sha256']), 'invalid wasm metadata')
    report={}
    files={str(f.relative_to(dist)):f for f in dist.rglob('*') if f.is_file()}
    require(set(routes)<=set(files),'missing budgeted route')
    require(not any(p.lower().endswith('.wasm') for p in files),'unexpected standalone WASM')
    require({p for p in files if p.endswith(('.js','.mjs','.cjs'))}=={'iframe-scenes.js'},'unexpected external JS')
    for name,limit in config['assets'].items():
        data=files[name].read_bytes()
        require(len(data)<=limit,f'{name}: asset {len(data)} > {limit}')
        require(not WASM.search(data.decode()),f'{name}: unexpected WASM runtime')
        report[name]={'bytes':len(data),'limit':limit}
    for name,f in files.items():
        if not name.lower().endswith('.html'):
            continue
        limits=routes.get(name)
        require(limits is not None or NORMAL.fullmatch(name),f'unbudgeted HTML route {name}')
        limits=limits or config['new_article']
        data=f.read_bytes()
        page=Page();page.feed(data.decode());page.close()
        require(page.active is None,f'{name}: unclosed script')
        js='\n'.join(page.scripts)
        size=sum(len(s.encode()) for s in page.scripts)
        require(len(data)<=limits['html'] and size<=limits['inline_js'],f'{name}: HTML/inline JS {len(data)}/{size} exceeds {limits}')
        expected=['/iframe-scenes.js'] if name=='writing/kitchen-sink/iframe/index.html' else []
        require(page.external==expected,f'{name}: unexpected script source {page.external}')
        require(not any(WASM.search(v) for v in page.references),f'{name}: unexpected WASM reference')
        if name in demos:
            encoded=re.findall(r'AGFzbQ[A-Za-z0-9+/=]+',js)
            require(len(encoded)==1 and 'WebAssembly.Module' in js and 'WebAssembly.Instance' in js,f'{name}: incorrect WASM demo')
            blob=base64.b64decode(encoded[0],validate=True)
            require(len(blob)==config['wasm_bytes'] and hashlib.sha256(blob).hexdigest()==config['wasm_sha256'],f'{name}: WASM mismatch')
        else:
            require(not WASM.search(js),f'{name}: unexpected WASM runtime')
        report[name]={'html':len(data),'inline_js':size,'limits':limits}
    return report

if __name__=='__main__':
    config=Path(__file__).with_name('payload-budget.json')
    print(json.dumps(check(Path(sys.argv[1]),json.loads(config.read_text())),indent=2))
