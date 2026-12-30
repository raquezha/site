import copy,json,pathlib,runpy,shutil,sys,tempfile,unittest
base=pathlib.Path(sys.argv.pop(1))
module=runpy.run_path(str(pathlib.Path(__file__).with_name('check-payload.py')))
check=module['check']
config=json.loads(pathlib.Path(__file__).with_name('payload-budget.json').read_text())
class Guards(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=pathlib.Path(self.tmp.name)/'dist'
        shutil.copytree(base,self.root)
        self.cfg=copy.deepcopy(config)
    def tearDown(self): self.tmp.cleanup()
    def edit(self, name, suffix):
        with (self.root/name).open('a') as f: f.write(suffix)
    def reject(self):
        with self.assertRaises(ValueError): check(self.root,self.cfg)
    def test_baseline(self): check(self.root,self.cfg)
    def test_injected_runtime(self):
        self.edit('index.html','<script>WebAssembly.instantiate(new Uint8Array())</script>');self.reject()
    def test_large_html(self):
        self.edit('index.html','x'*50000);self.reject()
    def test_large_js(self):
        self.edit('index.html','<script>'+ 'x'*5000+'</script>');self.reject()
    def test_bad_route(self):
        self.edit('oops.html','<p>new</p>');self.reject()
    def test_invalid_config(self):
        self.cfg['routes']['../bad.html']={'html':1,'inline_js':1};self.reject()
    def test_new_article(self):
        p=self.root/'writing/new-example/index.html';p.parent.mkdir();p.write_text('<p>New article</p>');check(self.root,self.cfg)
    def test_unexpected_external(self):
        self.edit('index.html','<script src="/iframe-scenes.js"></script>');self.reject()
    def test_wrong_wasm(self):
        p=self.root/'images/blood/Kinsena.html';p.write_text(p.read_text().replace('AGFzbQ','AGFzbR'));self.reject()
if __name__=='__main__':unittest.main()
