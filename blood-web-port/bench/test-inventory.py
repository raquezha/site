"""Run against complete evidence. Never modify the originals."""
import json
from PIL import Image
import shutil
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

site, browser, css = map(Path, sys.argv[1:])
validator = Path(__file__).with_name('check-three-way.py')
with TemporaryDirectory() as tmp:
    root = Path(tmp)
    for folder in [browser, css]:
        for p in folder.glob('*.png'):
            (root/p.name).symlink_to(p.resolve())
    def reject(case, mutate):
        x = json.loads((browser/'browser-results.json').read_text())
        c = json.loads((css/'css-motion.json').read_text())
        mutate(x, c)
        (root/'browser-results.json').write_text(json.dumps(x))
        (root/'css-motion.json').write_text(json.dumps(c))
        result = subprocess.run([sys.executable, validator, site, root, root], capture_output=True)
        if not result.returncode or b'AssertionError' not in result.stderr:
            raise RuntimeError((case, result.stderr[-500:]))
        print('rejected', case)
    for key in ['videos','scenes','css']:
        def records(x,c):
            return c if key=='css' else x[key]
        def drop(x,c):
            rows=records(x,c)
            rows[:]=[r for r in rows if r['width']!=rows[0]['width']]
        reject(key+' width',drop)
        reject(key+' empty',lambda x,c: records(x,c).clear())
        reject(key+' duplicate',lambda x,c: records(x,c).append(records(x,c)[0]))
        reject(key+' variant',lambda x,c: records(x,c)[0].update(name='stale'))
        reject(key+' sample',lambda x,c: records(x,c)[0]['files' if key=='css' else 'samples'].pop())
    for kind, fields in [('videos', ('slug', 'idx', 'width')), ('scenes', ('scene', 'width'))]:
        def remove_group(x, c):
            first = x[kind][0]
            x[kind] = [r for r in x[kind] if any(r[k] != first[k] for k in fields)]
        reject(kind+' group', remove_group)
    # These routes collided under the former punctuation-stripping filenames.
    def collision(x, c):
        first = dict(x['pages'][0])
        second = dict(first)
        first['route'], second['route'] = '/writing/a-b/', '/writing/a_b/'
        first['file'] = f"page-{second['route'].encode('utf-8').hex()}-{first['width']}-{first['name']}.png"
        second['file'] = f"page-{first['route'].encode('utf-8').hex()}-{second['width']}-{second['name']}.png"
        assert first['file'] != second['file']
        x['pages'].extend([first, second])
    reject('colliding route screenshot swap', collision)
    reject('page wrong image', lambda x,c: x['pages'][0].update(file=x['pages'][1]['file']))
    reject('page duplicate image', lambda x,c: x['pages'][1].update(file=x['pages'][0]['file']))
    reject('all',lambda x,c:(x.update(videos=[],scenes=[]),c.clear()))
    reject('video timestamp',lambda x,c:x['videos'][0]['samples'][0].update(requested=-1))
    reject('css timestamp',lambda x,c:c[0]['files'][0].update(t=-1))
    reject('scene identity',lambda x,c:x['scenes'][0].update(scene='stale'))
    reject('article missing frame', lambda x,c: x['articleFrames'].pop())
    reject('article state',lambda x,c:x['articleFrames'][0].update(state='stale'))
    reject('load trials',lambda x,c:x['loads'].clear())
    x = json.loads((browser/'browser-results.json').read_text())
    c = json.loads((css/'css-motion.json').read_text())
    (root/'browser-results.json').write_text(json.dumps(x))
    (root/'css-motion.json').write_text(json.dumps(c))
    # A complete but visibly wrong screenshot must still fail pixel parity.
    candidate = next(r for r in x['pages'] if r['name'] == 'blood-web')
    image = root/candidate['file']
    size = Image.open(image).size
    image.unlink()
    Image.new('RGB', size, (255, 0, 255)).save(image)
    result = subprocess.run([sys.executable, validator, site, root, root], capture_output=True)
    if not result.returncode or b'AssertionError' not in result.stderr:
        raise RuntimeError(('pixel regression', result.stderr[-500:]))
    print('rejected pixel regression')
    image.unlink()
    image.symlink_to((browser/image.name).resolve())
    missing = root/x['videos'][0]['samples'][0]['file']
    missing.unlink()
    result = subprocess.run([sys.executable, validator, site, root, root], capture_output=True)
    if not result.returncode or b'FileNotFoundError' not in result.stderr:
        raise RuntimeError(('missing image', result.stderr[-500:]))
    print('rejected missing image')
    missing.symlink_to((browser/missing.name).resolve())
    # An unpublished article has no generated page or article-frame evidence.
    without_article = root/'site-without-article'
    shutil.copytree(site, without_article, symlinks=True)
    for directory in ('dist', 'blood-dist', 'web-dist'):
        (without_article/directory/'writing/exploring-blood/index.html').unlink()
    x['pages'] = [r for r in x['pages'] if r['route'] != '/writing/exploring-blood/']
    x['articleFrames'] = []
    (root/'browser-results.json').write_text(json.dumps(x))
    result = subprocess.run([sys.executable, validator, without_article, root, root], capture_output=True)
    if result.returncode:
        raise RuntimeError(('article absent', result.stderr[-1000:]))
    print('accepted absent article')
