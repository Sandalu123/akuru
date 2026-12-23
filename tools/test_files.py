import os, sys, tempfile, zipfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import files

d = tempfile.mkdtemp()
fails = 0
def check(name, ok):
    global fails
    if not ok: fails += 1; print("FAIL", name)

TEXT = "අම්මා නම් Windows\r\nපෙරේරා"
p = os.path.join(d, "a.txt")
open(p, "w", encoding="utf-8", newline="").write(TEXT)
leg = files.convert_file(p, files.TO_LEGACY)
back = files.convert_file(leg, files.TO_UNICODE)
check("txt round trip", files.read_text(back) == TEXT)
check("no overwrite", files.convert_file(p, files.TO_LEGACY) != leg)

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
XML = ('<?xml version="1.0" encoding="UTF-8"?><w:document %s><w:body><w:p><w:r><w:rPr><w:b/></w:rPr>'
       '<w:t>අම්මා Windows පෙරේරා</w:t></w:r><w:r><w:t>plain</w:t></w:r></w:p></w:body></w:document>' % W)
doc = os.path.join(d, "b.docx")
with zipfile.ZipFile(doc, "w") as z:
    z.writestr("word/document.xml", XML); z.writestr("other.bin", b"keep")
leg = files.convert_file(doc, files.TO_LEGACY, "FM Abhaya")
with zipfile.ZipFile(leg) as z:
    x = z.read("word/document.xml").decode(); check("other parts kept", z.read("other.bin") == b"keep")
check("legacy font set", 'w:ascii="FM Abhaya"' in x)
check("english untouched", ">Windows <" in x and ">plain<" in x)
check("no sinhala left", "අ" not in x)
back = files.convert_file(leg, files.TO_UNICODE)
with zipfile.ZipFile(back) as z:
    y = z.read("word/document.xml").decode()
check("docx back to unicode", "අම්මා" in y and "පෙරේරා" in y and "Windows" in y)

print("file tests:", "OK" if not fails else "%d failed" % fails)
sys.exit(1 if fails else 0)
