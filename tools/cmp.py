import json,sys
sys.path.insert(0,"src");import engine
js="".join(open(r"D:\Projects\SinhalaTyper\tools\oracle_part%d.json"%i,encoding="utf-8").read() for i in range(3))
res=json.loads(js)
bad=[]
for u,o in res:
    ours=engine.to_legacy(u)
    if ours!=o: bad.append((u,o,ours))
print(len(res),"tests;",len(bad),"mismatches")
def show(s): return " ".join("%02X"%ord(c) if ord(c)<0x80 or ord(c)>0xff else "U+%04X"%ord(c) for c in s)
json.dump(bad,open(r"D:\Projects\SinhalaTyper\tools\bad.json","w",encoding="utf-8"),ensure_ascii=False)
for u,o,ours in bad[:60]: print(ascii(u),"->oracle",ascii(o),"ours",ascii(ours))
