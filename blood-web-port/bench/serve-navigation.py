import functools,gzip,http.server,io,json,pathlib,re,sys,time
port=int(sys.argv[1]);variant=pathlib.Path(sys.argv[2]);fontdir=pathlib.Path(sys.argv[3]);log=pathlib.Path(sys.argv[4])
class Handler(http.server.SimpleHTTPRequestHandler):
    protocol_version="HTTP/1.1"
    def log_message(self,*args):pass
    def end_headers(self):
        self.send_header("Cache-Control","public, max-age=600")
        super().end_headers()
    def send_head(self):
        self.range=None
        path=pathlib.Path(self.translate_path(self.path))
        if self.path.startswith("/__font-fixture/"):
            path=fontdir/pathlib.Path(self.path.split("?",1)[0]).name
        if path.is_dir():
            if not self.path.split("?",1)[0].endswith("/"):return super().send_head()
            path=path/"index.html"
        if not path.is_file():return super().send_head()
        content=path.read_bytes()
        if path.suffix==".html":
            # Identical benchmark-only rewrite to checked-in font fixtures, no
            # Playwright request interception (which disables HTTP caching).
            s=content.decode()
            s=re.sub(r'<link[^>]*rel="preconnect"[^>]*https://fonts\.(?:googleapis|gstatic)\.com[^>]*>','',s)
            s=re.sub(r'https://fonts\.googleapis\.com/css2\?[^"]+','/__font-fixture/inter.css',s)
            content=s.encode()
        if path.name=="inter.css":
            content=re.sub(rb'https://fonts\.gstatic\.com/s/inter/[^/]+/',b'/__font-fixture/',content)
        content_type=self.guess_type(str(path));status=200;headers={}
        req=self.headers.get("Range")
        if req:
            m=re.fullmatch(r"bytes=(\d+)-(\d*)",req)
            if m:
                a=int(m[1]);b=min(int(m[2]) if m[2] else len(content)-1,len(content)-1)
                if a>b:self.send_error(416);return None
                headers["Content-Range"]=f"bytes {a}-{b}/{len(content)}";headers["Accept-Ranges"]="bytes";content=content[a:b+1];status=206
        elif path.suffix in {".html",".css",".js",".svg",".xml"} and "gzip" in self.headers.get("Accept-Encoding",""):
            content=gzip.compress(content,mtime=0);headers["Content-Encoding"]="gzip";headers["Vary"]="Accept-Encoding"
        self.send_response(status);self.send_header("Content-Type",content_type);self.send_header("Content-Length",str(len(content)))
        for key,value in headers.items():self.send_header(key,value)
        self.end_headers()
        with log.open("a") as f:f.write(json.dumps({"t":time.time(),"path":self.path,"purpose":self.headers.get("Sec-Purpose") or self.headers.get("Purpose") or "", "bodyBytes":len(content),"status":status})+"\n")
        return io.BytesIO(content)
class Server(http.server.ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], (ConnectionResetError, BrokenPipeError)):
            super().handle_error(request, client_address)
Server(("127.0.0.1",port),functools.partial(Handler,directory=str(variant))).serve_forever()
