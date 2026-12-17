import json
js="".join(open(r"D:\Projects\SinhalaTyper\tools\oracle_part%d.json"%i,encoding="utf-8").read() for i in range(3))
O=dict(json.loads(js))
cons="කඛගඝඞඟචඡජඣඤඦටඨඩඪණඬතථදධනඳපඵබභමඹයරලවශෂසහළෆඥ"
GEN={"ා":"d","ැ":"e","ෑ":"E","ි":"s","ී":"S","ු":"q","ූ":"Q"}
def lit(s): return '"' + "".join(c if (32<=ord(c)<127 and c not in '"\\') else "\\x%02x"%ord(c) if ord(c)<256 else "\\u%04x"%ord(c) for c in s) + '"'
base={c:O[c] for c in cons}
hal={c:O[c+"්"] for c in cons if O[c+"්"]!=O[c]+"a"}
pre={}
for c in cons:
    for s,g in GEN.items():
        if O[c+s]!=O[c]+g: pre[c+s]=O[c+s]
vow={v:O[v] for v in "අආඇඈඉඊඋඌඍඎඏඐඑඒඓඔඕඖ"}
lig={k:O[k] for k in ("ක්‍ෂ","ශ්‍රී")}
Z="\u200d"
rk={c:O[c+"\u0dca"+Z+"\u0dbb"] for c in cons if c!="\u0dbb" and O[c+"\u0dca"+Z+"\u0dbb"]!=O[c]+"%"}
rpre=[c+s_ for c in cons for s_ in "\u0dd2\u0dd3" if (c+s_) in pre and O[c+"\u0dca"+Z+"\u0dbb"+s_]==pre[c+s_]+"%"]
rem=[c for c in hal if O[c+"\u0dca"+Z+"\u0dbb\u0dda"]=="f"+hal[c]+"%"]
def d(name,dd): return name+" = {\n"+"".join("    %s: %s,\n"%(lit(k),lit(v)) for k,v in dd.items())+"}\n"
open(r"D:\Projects\SinhalaTyper\src\legacy_data.py","w",encoding="utf-8").write(
 '"""FM-font (Abhaya/Malithi family) glyph codes, verified against helakuru.lk legacy conversion."""\n'+
 d("BASE",base)+d("HALF",hal)+d("PRE",pre)+d("VOWELS",vow)+d("LIGATURES",lig)+d("RAKA_GLYPH",rk)+"RAKA_PRE = %r\n"%(rpre,)+"RAKA_E_MERGE = %r\n"%("".join(rem),))
print(len(base),len(hal),len(pre))
