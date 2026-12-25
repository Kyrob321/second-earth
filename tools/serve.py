import http.server,sys,functools
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(s): s.send_header('Cache-Control','no-store'); super().end_headers()
    def log_message(s,*a): pass
http.server.ThreadingHTTPServer((sys.argv[3] if len(sys.argv)>3 else '127.0.0.1',int(sys.argv[1])),functools.partial(H,directory=sys.argv[2])).serve_forever()
