import http.server,functools,sys,pathlib,re
class Handler(http.server.SimpleHTTPRequestHandler):
 def send_head(self):
  self.range=None
  path=pathlib.Path(self.translate_path(self.path))
  if path.is_dir():
   if not self.path.split('?',1)[0].endswith('/'): return super().send_head()
   path=path/'index.html'
  if not path.is_file():return super().send_head()
  req=self.headers.get('Range')
  if not req:return super().send_head()
  m=re.fullmatch(r'bytes=(\d+)-(\d*)',req)
  size=path.stat().st_size
  if not m:return super().send_head()
  start=int(m[1]);end=min(int(m[2]) if m[2] else size-1,size-1)
  if start>end:self.send_error(416);return None
  f=path.open('rb');f.seek(start);self.range=end-start+1
  self.send_response(206);self.send_header('Content-type',self.guess_type(str(path)));self.send_header('Content-Length',str(self.range));self.send_header('Content-Range',f'bytes {start}-{end}/{size}');self.send_header('Accept-Ranges','bytes');self.end_headers()
  return f
 def copyfile(self,src,dst):
  remain=getattr(self,'range',None)
  if remain is None:return super().copyfile(src,dst)
  while remain:
   buf=src.read(min(remain,65536))
   if not buf:break
   dst.write(buf);remain-=len(buf)
http.server.ThreadingHTTPServer(('127.0.0.1',int(sys.argv[1])),functools.partial(Handler,directory=sys.argv[2])).serve_forever()
