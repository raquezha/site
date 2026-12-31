"""Small local contract tests; actual renderer comparisons are exercised by author-preflight itself."""
import importlib.util
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('author_preflight',HERE/'author-preflight.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)

class AuthoringTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
    def tearDown(self):
        self.temp.cleanup()
    def file(self,rel,text):
        f=self.root/rel;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(text);return f
    def test_missing_asset_and_anchor(self):
        article=self.file('dist/writing/example/index.html','<img src="/missing.svg"><a href="#absent">test</a>')
        with self.assertRaisesRegex(ValueError,'Missing local link/asset'):
            mod.verify_refs(self.root/'dist','/writing/example/')
        self.file('dist/missing.svg','<svg/>')
        with self.assertRaisesRegex(ValueError,'Missing local anchor'):
            mod.verify_refs(self.root/'dist','/writing/example/')
        article.write_text(article.read_text()+'<div id="absent"></div>')
        self.assertIn('absent',mod.verify_refs(self.root/'dist','/writing/example/').ids)
    def test_explicit_asset_only(self):
        source=self.file('external.png','fixture')
        work=self.root/'work';work.mkdir()
        mod.overlay_asset(work,source,'public/images/demo.png')
        self.assertEqual((work/'public/images/demo.png').read_text(),'fixture')
        for target in ('../secret','public/../../secret','public/.env','/etc/passwd'):
            with self.assertRaises(ValueError):mod.overlay_asset(work,source,target)
    def test_tracked_snapshot_does_not_copy_private_untracked_files(self):
        source=self.root/'source';source.mkdir()
        subprocess.run(['git','init','-q',str(source)],check=True)
        self.file('source/public/approved.svg','tracked')
        self.file('source/public/secret.svg','private')
        self.file('source/src/content/writing/private.md','private')
        subprocess.run(['git','-C',str(source),'add','public/approved.svg'],check=True)
        work=self.root/'work';work.mkdir()
        mod.tracked_snapshot(source,work)
        self.assertTrue((work/'public/approved.svg').exists())
        self.assertFalse((work/'public/secret.svg').exists())
        self.assertFalse((work/'src/content/writing/private.md').exists())
    def test_native_release_color_checker_rejects_bad_kotlin_color(self):
        checker=self.root/'blood-port/check-code-colors.py';checker.parent.mkdir()
        shutil.copy2(HERE.parent/'blood-port/check-code-colors.py',checker)
        html='<pre data-language="kotlin"><code><span style="color:#D73A49">val</span> x</code></pre>'
        self.file('dist/writing/example/index.html',html)
        f=self.file('web-dist/writing/example/index.html',html)
        mod.strict_colors(self.root,'example',False)
        f.write_text(html.replace('#D73A49','#FF00FF'))
        with self.assertRaisesRegex(ValueError,'Code text/language/color mismatch'):
            mod.strict_colors(self.root,'example',False)
if __name__=='__main__':unittest.main()
