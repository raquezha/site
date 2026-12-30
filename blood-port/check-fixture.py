"""Run the compiled Blood binary against synthetic metadata; no real drafts read or modified."""
from pathlib import Path
import tempfile,sys,shutil,subprocess,xml.etree.ElementTree as ET,json
exe=Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory(prefix='bloodsite-fixture-') as tmp:
 root=Path(tmp); (root/'public').mkdir(); content=root/'src/content/writing/posts';content.mkdir(parents=True)
 shutil.copytree(Path(__file__).parent/'templates',root/'blood-port/templates')
 cases={
 'early_note.md':'title: Early note\ncreated: "2026-12-01"',
 'hidden_flag.md':'title: Hidden flag\ndate: "2026-12-27"\ndraft: true',
 'override.md':'title: Field note\ndate: "2026-12-01"\ncreated: "2026-12-20"\nrouteOverride: "/writing/field-note/"',
 'hidden_status.md':'title: Hidden status\ndate: "2026-12-26"\nstatus: DRAFT'}
 for name,yaml in cases.items(): (content/name).write_text(f'---\n{yaml}\n---\nFixture.\n')
 out=root/'output';subprocess.run([str(exe),str(root),str(out)],check=True)
 items=[(i.findtext('title'),i.findtext('link'),i.findtext('pubDate'))for i in ET.parse(out/'rss.xml').findall('.//item')]
 expect=[('Early note','https://raquezha.net/writing/early-note/','Tue, 01 Dec 2026 00:00:00 GMT'),('Field note','https://raquezha.net/writing/field-note/','Tue, 01 Dec 2026 00:00:00 GMT')]
 assert items==expect,(items,expect)
 assert not (out/'writing/hidden-flag').exists() and not (out/'writing/hidden-status').exists()
 print(json.dumps({'fixture_count':4,'published':items,'drafts_excluded':2,'status':'pass'},indent=2))
