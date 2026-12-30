"""Create and verify an evidence manifest for a single CI job."""
import hashlib
import json
import sys
from pathlib import Path

mode, directory = sys.argv[1:]
root = Path(directory)
manifest = root / 'evidence-manifest.json'

def inventory():
    result = {}
    for path in sorted(root.rglob('*')):
        if path.is_symlink():
            raise ValueError(f'Symlink in evidence: {path}')
        if path.is_file() and path != manifest:
            result[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    if not result:
        raise ValueError('Empty evidence')
    return result

if mode == 'create':
    manifest.write_text(json.dumps(inventory(), sort_keys=True, separators=(',', ':')))
elif mode == 'verify':
    expected = json.loads(manifest.read_text())
    if expected != inventory():
        raise ValueError('Missing, unexpected, or modified evidence')
else:
    raise ValueError(mode)
