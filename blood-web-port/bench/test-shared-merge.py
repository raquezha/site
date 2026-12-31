"""Ensure load evidence cannot be silently omitted or combined twice."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

script = Path(__file__).with_name('merge-browser-results.py')
keys = ('loads', 'pages', 'videos', 'scenes', 'articleFrames', 'composeArticle')
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    a, b = root/'loads.json', root/'visual.json'
    def invoke(loads, visual):
        a.write_text(json.dumps(loads))
        b.write_text(json.dumps(visual))
        return subprocess.run([sys.executable, script, a, b], capture_output=True).returncode
    loads = {key: [] for key in keys}
    visual = {key: [] for key in keys}
    loads['loads'] = list(range(48))
    assert invoke(loads, visual) == 0
    assert len(json.loads(b.read_text())['loads']) == 48
    for bad in ([], list(range(47)), list(range(49))):
        assert invoke(loads | {'loads': bad}, visual) != 0
    assert invoke(loads, visual | {'loads':[1]}) != 0
    assert invoke(loads | {'pages':[1]}, visual) != 0
    assert invoke({key:value for key,value in loads.items() if key != 'scenes'}, visual) != 0
print('Missing and overlapping load evidence rejected')
