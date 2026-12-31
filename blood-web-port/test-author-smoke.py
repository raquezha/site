"""Run the actual authoring preflight on a disposable synthetic draft."""
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent.parent
draft_text = '''---
title: "CI authoring preflight fixture"
date: "2026-01-01"
status: "draft"
description: "Synthetic local-only CI fixture."
---

# Synthetic authoring fixture

```kotlin
val answer = 42
```
'''
with tempfile.TemporaryDirectory(prefix='author-preflight-test-') as folder:
    draft = Path(folder) / 'fixture.md'
    draft.write_text(draft_text)
    subprocess.run([
        sys.executable, root/'blood-web-port/author-preflight.py',
        'ci-authoring-fixture', draft, '--checkout', root, '--visual', '--no-cache'
    ], check=True)
