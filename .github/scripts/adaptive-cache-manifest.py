"""Manifest the complete set of downloaded APT archives in an optional cache."""
import hashlib
import json
import sys
from pathlib import Path

mode, folder = sys.argv[1:]
root = Path(folder)
manifest = root / 'verified-cache-manifest.json'

def contents():
    result = {}
    total = 0
    for path in sorted(root.glob('*.deb')):
        if path.is_symlink() or not path.is_file():
            raise ValueError('Invalid archive path')
        size = path.stat().st_size
        total += size
        if size <= 0 or size > 64 * 1024 * 1024 or total > 300 * 1024 * 1024 or len(result) >= 300:
            raise ValueError('Archive set exceeds safe limits')
        result[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    if not result:
        raise ValueError('Empty archive set')
    return result

if mode == 'create':
    root.mkdir(parents=True, exist_ok=True)
    manifest.write_text(json.dumps(contents(), sort_keys=True, separators=(',', ':')))
elif mode == 'verify':
    expected = json.loads(manifest.read_text())
    if not isinstance(expected, dict) or expected != contents():
        raise ValueError('Incomplete or modified cache')
    print(len(expected))
else:
    raise ValueError(mode)
