#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
mkdir -p font-fixture
curl -fsSL -A 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/156.0.0.0 Safari/537.36' 'https://fonts.googleapis.com/css2?family=Inter:ital,opsz,wght@0,14..32,400..700;1,14..32,400..700&display=swap' -o font-fixture/inter.css
python - <<'PY'
from pathlib import Path
import re,subprocess
d=Path('font-fixture')
for url in set(re.findall(r'url\((https://fonts.gstatic.com/[^)]+)\)',(d/'inter.css').read_text())):
 subprocess.run(['curl','-fsSL',url,'-o',str(d/url.rsplit('/',1)[1])],check=True)
PY
cd ..
sha256sum -c blood-port/font-fixture.sha256
