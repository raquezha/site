"""Combine disjoint browser results and reject missing or overlapping categories."""
import json
import sys
from pathlib import Path

loads_path, visual_path = map(Path, sys.argv[1:])
loads = json.loads(loads_path.read_text())
visual = json.loads(visual_path.read_text())
keys = {'loads', 'pages', 'videos', 'scenes', 'articleFrames', 'composeArticle'}
if set(loads) != keys or set(visual) != keys:
    raise ValueError('Missing or unexpected browser category')
if len(loads['loads']) != 48 or visual['loads'] or any(loads[key] for key in keys - {'loads'}):
    raise ValueError('Incomplete or overlapping load-trial evidence')
visual['loads'] = loads['loads']
visual_path.write_text(json.dumps(visual, indent=2))
