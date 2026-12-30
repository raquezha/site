"""Compare the synthetic article on independent Astro and Blood outputs."""
from pathlib import Path
import re,json,sys
a=(Path(sys.argv[1])/'writing/blood-unknown-fixture/index.html').read_text()
b=(Path(sys.argv[2])/'writing/blood-unknown-fixture/index.html').read_text()
def result(s):
 return dict(heading_ids=re.findall(r'<h2 id="([^"]+)">',s),footnote_refs=len(re.findall(r'<a [^>]*data-footnote-ref[ >]',s)),footnote_contains_continuation=bool(re.search(r'<section data-footnotes.*Second paragraph',s,re.S)),inline_literal='<code>[^repeat]</code>' in s,fence_literal='[^repeat]' in re.search(r'<pre.*?</pre>',s,re.S).group(0),url=re.findall(r'<a href="https://example.com/[^"]+">',s),poetry='post--poetry' in s,task_count=len(re.findall(r'class="task-list-item"',s)))
r={'reference':result(a),'blood':result(b)}
r['mismatches']=[key for key in r['reference'] if r['reference'][key]!=r['blood'][key]]
print(json.dumps(r,indent=2))
assert not r['mismatches']
