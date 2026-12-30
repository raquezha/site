"""Exercise evidence rejection for omissions, unexpected files and content swaps."""
import subprocess
import sys
import tempfile
from pathlib import Path

script = Path(__file__).with_name('evidence-manifest.py')
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    first, second = root/'first.png', root/'second.png'
    first.write_bytes(b'first')
    second.write_bytes(b'second')
    def run(mode):
        return subprocess.run([sys.executable, script, mode, root], capture_output=True).returncode
    assert run('create') == 0 and run('verify') == 0
    first.unlink()
    assert run('verify') != 0
    first.write_bytes(b'second')
    second.write_bytes(b'first')
    assert run('verify') != 0
    first.write_bytes(b'first')
    second.write_bytes(b'second')
    (root/'extra').write_text('extra')
    assert run('verify') != 0
    (root/'extra').unlink()
    assert run('verify') == 0
print('Evidence omissions, swaps and unexpected files rejected')
