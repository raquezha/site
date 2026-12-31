"""Test missing, modified and extra cached archives."""
from pathlib import Path
import subprocess
import sys
import tempfile

script = Path(__file__).with_name('adaptive-cache-manifest.py')
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    first, second = root/'a_1_amd64.deb', root/'b_1_amd64.deb'
    first.write_bytes(b'a')
    second.write_bytes(b'b')
    def run(mode):
        return subprocess.run([sys.executable, script, mode, root], capture_output=True).returncode
    assert run('create') == 0 and run('verify') == 0
    first.unlink()
    assert run('verify') != 0
    first.write_bytes(b'wrong')
    assert run('verify') != 0
    first.write_bytes(b'a')
    (root/'extra_1_amd64.deb').write_bytes(b'x')
    assert run('verify') != 0
    (root/'extra_1_amd64.deb').unlink()
    assert run('verify') == 0
print('Missing, modified, and unexpected cached archives rejected')
