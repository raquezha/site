import http.server, functools, sys, pathlib
class Handler(http.server.SimpleHTTPRequestHandler):
    def send_error(self, code, message=None, explain=None):
        if code==404:
            page=pathlib.Path(self.directory)/'404.html'
            if page.is_file():
                body=page.read_bytes()
                self.send_response(404);self.send_header('Content-type','text/html; charset=utf-8')
                self.send_header('Content-Length',str(len(body)));self.end_headers()
                if self.command!='HEAD':self.wfile.write(body)
                return
        super().send_error(code,message,explain)
http.server.ThreadingHTTPServer(('127.0.0.1',int(sys.argv[1])),functools.partial(Handler,directory=sys.argv[2])).serve_forever()
