import os, re, sys, mimetypes
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
mimetypes.add_type("video/mp4",".mp4"); mimetypes.add_type("image/webp",".webp")
mimetypes.add_type("application/vnd.openxmlformats-officedocument.presentationml.presentation",".pptx")
class H(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Accept-Ranges","bytes"); self.send_header("Cache-Control","no-cache" if self.path.split("?")[0].endswith(("/",".html")) else "public, max-age=300"); super().end_headers()
    def send_head(self):
        rng=self.headers.get("Range"); path=self.translate_path(self.path)
        if not rng or not os.path.isfile(path): return super().send_head()
        m=re.match(r"bytes=(\d*)-(\d*)",rng); size=os.path.getsize(path)
        start=int(m.group(1)) if m.group(1) else size-int(m.group(2)); end=int(m.group(2)) if m.group(1) and m.group(2) else size-1
        end=min(end,size-1); f=open(path,"rb"); f.seek(start); self._remain=end-start+1
        self.send_response(206); self.send_header("Content-Type",self.guess_type(path))
        self.send_header("Content-Range",f"bytes {start}-{end}/{size}"); self.send_header("Content-Length",str(self._remain)); self.end_headers(); return f
    def copyfile(self, src, dst):
        n=getattr(self,"_remain",None)
        if n is None: return super().copyfile(src,dst)
        while n>0:
            b=src.read(min(65536,n))
            if not b: break
            dst.write(b); n-=len(b)
        self._remain=None
os.chdir(os.path.dirname(os.path.abspath(__file__)))
ThreadingHTTPServer(("0.0.0.0",int(sys.argv[1]) if len(sys.argv)>1 else 8080),H).serve_forever()
