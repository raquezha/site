"""Deterministic mixed Markdown corpus; no actual articles or secrets."""
import random
from pathlib import Path
import sys
root=Path(sys.argv[1]); root.mkdir(parents=True,exist_ok=True)
r=random.Random(20261228)
for i in range(64):
 heading=r.choice(['Repeat','Café & tools 🤔','数字 １２３','Line 2026','Another heading'])
 paragraph=r.choice(['He said "hello". It\'s fine... 1--2.','Filipino ₱595.91. 日本語.','~short~ ~~long~~ and **bold**.','Escaped \\[^ref] and real [^ref].','Bare https://example.com/path_(ok).','Bare www.example.com and user@example.com.'])
 fence=r.choice(['```text','~~~text','````text','   ```text'])
 close=fence.split('text')[0]
 code=r.choice(['[^ref] literal','[^fake]: inside code','<svg> & "quotes"','first\nsecond','₱ 日本語 emoji 🤔'])
 block=r.choice(['- [x] Checked\n- [ ] Unchecked','> A quote.\n> Second line.','| One | Two |\n| --- | --- |\n| x | y |','<div class="callout">Literal [^ref].</div>'])
 note=r.choice(['First line.','First line.\n\n    Second paragraph.','A [link](https://example.com).'])
 parts=[f'## {heading}',paragraph,f'{fence}\n{code}\n{close}',block,f'## {heading}', 'Real reference [^ref].',f'[^ref]: {note}']
 title=f'Seeded future case {i:02d}'
 metadata=f'---\ntitle: "{title}"\ndate: "2026-12-28"\nstatus: "published"\n---\n'
 target=root/f'seeded-future-{i:02d}.md'
 if target.exists():raise RuntimeError('Seeded fixture collision: '+target.name)
 target.write_text(metadata+'\n\n'.join(parts)+'\n')
