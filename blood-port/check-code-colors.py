"""Compare source code text and effective inline foreground color per visible character.
This is an additional semantic check, not a replacement for browser screenshot comparison.
"""
from pathlib import Path
from html.parser import HTMLParser
import re,json,sys
class Code(HTMLParser):
    def __init__(self): super().__init__();self.stack=[];self.out=[]
    def handle_starttag(self,tag,attrs):
        m=re.search(r'(?<![-])color:(#[A-Fa-f0-9]+)',dict(attrs).get('style',''))
        self.stack.append(m.group(1).upper() if m else (self.stack[-1] if self.stack else ''))
    def handle_endtag(self,tag):
        if self.stack:self.stack.pop()
    def handle_data(self,d):self.out.extend((c,self.stack[-1] if self.stack else '')for c in d)
baseline=Path(sys.argv[1] if len(sys.argv)>1 else 'dist')
candidate=Path(sys.argv[2] if len(sys.argv)>2 else 'blood-dist')
records=[]
for f in sorted(baseline.glob('writing/*/index.html')):
    raw=f.read_text();other=(candidate/f.relative_to(baseline)).read_text()
    a=re.findall(r'<pre[^>]*>.*?</pre>',raw,re.S)
    b=re.findall(r'<pre[^>]*>.*?</pre>',other,re.S)
    assert len(a)==len(b),(f,len(a),len(b))
    for i,(x,y) in enumerate(zip(a,b)):
        p,q=Code(),Code();p.feed(x);q.feed(y)
        lang=re.search('data-language="([^"]+)"',x).group(1)
        candidate_lang=re.search('data-language="([^"]+)"',y).group(1)
        same_text=[c for c,_ in p.out]==[c for c,_ in q.out]
        diff=sum(1 for (c,a1),(_,b1)in zip(p.out,q.out)if not c.isspace() and a1!=b1)
        records.append({'route':f.parent.name,'block':i,'language':lang,'candidate_language':candidate_lang,'same_text':same_text,'nonspace_inline_color_mismatches':diff})
print(json.dumps(records,indent=2))
if "--report-only" not in sys.argv: assert all(x['same_text'] and x['language']==x['candidate_language'] and x['nonspace_inline_color_mismatches']==0 for x in records)
