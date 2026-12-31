"""Hash browser files for a comparison with a fresh official download."""
import hashlib
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
items = {}
for path in sorted(root.rglob('*')):
    relative = path.relative_to(root)
    if relative.parts[0].startswith(('chromium-', 'chromium_headless_shell-', 'ffmpeg-')) and path.is_file():
        items[relative.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
if not items:
    raise SystemExit('No browser files found')
print(json.dumps(items, sort_keys=True))
