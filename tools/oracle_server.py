import json, http.server, sys
Z="\u200d"
cons=list("කඛගඝඞඟචඡජඣඤඦටඨඩඪණඬතථදධනඳපඵබභමඹයරලවශෂසහළෆඥ")
signs=["","\u0dca","ා","ැ","ෑ","ි","ී","ු","ූ","ෘ","ෲ","ෙ","ේ","ෛ","ො","ෝ","ෞ","ං","ඃ"]
tests=[]
for c in cons:
    for s in signs: tests.append(c+s)
    for extra,name in (("\u0dca"+Z+"ර","R"),("\u0dca"+Z+"ය","Y")):
        for s in ["","ා","ැ","ි","ී","ු","ූ","ෙ","ේ","ො","ෝ"]: tests.append(c+extra+s)
    tests.append("ර්"+c); tests.append(c+"්"+"ක"); tests.append(c+"ා"+"ක්")
tests += list("අආඇඈඉඊඋඌඍඎඏඐඑඒඓඔඕඖ")
tests += list("0123456789")
tests += list(",.:;()?!'\"/%*=+-{}[]<>&@#$^_~|\\")
tests += ["ක්ෂ","ක්‍ෂ","ශ්‍රී","ද්වි","ත්වා","ස්ත්‍රී","ර්ය","ර්‍ය","ම්ම","න්න","ග්ග","ට්ට","ල්ල","ඩ්ඩ","ස්ස","ත්ත","ද්ද","ප්ප","ක්ක","ච්ච","ජ්ජ","ණ්ඩ","න්ද","ඳ","ඟ","ඬ","ඹ","ම්බ","ං","ඃ"]
tests=list(dict.fromkeys(tests))
class H(http.server.BaseHTTPRequestHandler):
    def _c(self):
        self.send_header("Access-Control-Allow-Origin","*");self.send_header("Access-Control-Allow-Headers","*");self.send_header("Access-Control-Allow-Methods","*")
    def do_OPTIONS(self): self.send_response(204);self._c();self.end_headers()
    def do_GET(self):
        if self.path.startswith("/save"):
            import urllib.parse as u
            q=u.parse_qs(u.urlparse(self.path).query);i=q["i"][0]
            open(r"D:\Projects\SinhalaTyper\tools\oracle_%s.json"%i,"w",encoding="utf-8").write(q["d"][0])
            self.send_response(200);self._c();self.send_header("Content-Type","image/gif");self.end_headers();self.wfile.write(b"GIF89a");return
        b=json.dumps(tests,ensure_ascii=False).encode();self.send_response(200);self._c();self.send_header("Content-Type","application/json; charset=utf-8");self.end_headers();self.wfile.write(b)
    def do_POST(self):
        n=int(self.headers["Content-Length"]);d=self.rfile.read(n)
        open(r"D:\Projects\SinhalaTyper\tools\oracle_out.json","wb").write(d);self.send_response(200);self._c();self.end_headers();self.wfile.write(b"ok")
    def log_message(self,*a):pass
json.dump(tests,open(r"D:\Projects\SinhalaTyper\tools\tests.json","w",encoding="utf-8"),ensure_ascii=False)
print(len(tests),flush=True)
http.server.HTTPServer(("127.0.0.1",8765),H).serve_forever()

