import json,sys
sys.path.insert(0,"src");import engine
js="".join(open(r"D:\Projects\SinhalaTyper\tools\oracle_w%d.json"%i,encoding="utf-8").read() for i in range(8))
res=json.loads(js)
bad=[(u,o,engine.to_legacy(u)) for u,o in res if engine.to_legacy(u)!=o]
print(len(res),"words;",len(bad),"mismatches")
for u,o,x in bad[:25]: print(ascii(u),"oracle",ascii(o),"ours",ascii(x))
