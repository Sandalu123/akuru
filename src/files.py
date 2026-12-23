"""Convert .txt and .docx files between Unicode and legacy. Originals are never overwritten."""
import os, re, zipfile
from xml.dom import minidom
import engine, reverse

TO_LEGACY, TO_UNICODE = "legacy", "unicode"
EXTS = (".txt", ".docx")
_SINHALA = re.compile("[\u0d80-\u0dff\u200d]")

def out_path(path, direction):
    stem, ext = os.path.splitext(path)
    p, n = "%s-%s%s" % (stem, direction, ext), 2
    while os.path.exists(p):
        p, n = "%s-%s-%d%s" % (stem, direction, n, ext), n + 1
    return p

def read_text(path):
    data = open(path, "rb").read()
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252")        # legacy files are often saved as ANSI

def _fonts(run):
    for rpr in run.getElementsByTagName("w:rPr"):
        for f in rpr.getElementsByTagName("w:rFonts"):
            return f.getAttribute("w:ascii") or f.getAttribute("w:hAnsi")
    return ""

def _set_font(doc, run, font):
    rprs = [c for c in run.childNodes if c.nodeName == "w:rPr"]
    if rprs:
        rpr = rprs[0]
    else:
        rpr = doc.createElement("w:rPr"); run.insertBefore(rpr, run.firstChild)
    for old in [c for c in rpr.childNodes if c.nodeName == "w:rFonts"]:
        rpr.removeChild(old)
    f = doc.createElement("w:rFonts")
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        f.setAttribute(a, font)
    # rStyle must stay first inside rPr
    after = [c for c in rpr.childNodes if c.nodeName != "w:rStyle"]
    rpr.insertBefore(f, after[0] if after else None)

def _text_of(t):
    return "".join(c.data for c in t.childNodes if c.nodeType == c.TEXT_NODE)

def _put(doc, t, value):
    while t.firstChild:
        t.removeChild(t.firstChild)
    t.appendChild(doc.createTextNode(value))
    t.setAttribute("xml:space", "preserve")

def _pieces(text):
    """Split into (is_english, chunk); spaces stay with the chunk before them."""
    out = []
    for m in re.finditer(r"[A-Za-z][A-Za-z0-9'\u2019\- ]*|[^A-Za-z]+", text):
        eng = m.group()[0].isascii() and m.group()[0].isalpha()
        out.append((eng, m.group()))
    return out

def convert_xml(xml, direction, legacy_font, unicode_font="Iskoola Pota", overrides=None):
    doc = minidom.parseString(xml)
    for run in list(doc.getElementsByTagName("w:r")):
        texts = [c for c in run.childNodes if c.nodeName == "w:t"]
        if not texts:
            continue
        if direction == TO_UNICODE:
            if not _fonts(run).upper().startswith(("FM", "DL")):
                continue                     # only text that is visibly in a legacy font
            for t in texts:
                _put(doc, t, reverse.to_unicode(_text_of(t)))
            _set_font(doc, run, unicode_font)
            continue
        whole = "".join(map(_text_of, texts))
        if not _SINHALA.search(whole):
            continue
        # one run per Sinhala / English stretch, so English keeps its own font
        parent = run.parentNode
        for english, chunk in _pieces(whole):
            piece = run.cloneNode(True)
            for extra in [c for c in piece.childNodes if c.nodeName != "w:rPr"]:
                piece.removeChild(extra)
            t = doc.createElement("w:t")
            _put(doc, t, chunk if english else engine.convert_document(chunk, False, overrides))
            piece.appendChild(t)
            if not english:
                _set_font(doc, piece, legacy_font)
            parent.insertBefore(piece, run)
        # keep tabs, breaks and drawings that were in the original run
        for t in texts:
            run.removeChild(t)
        if not [c for c in run.childNodes if c.nodeName != "w:rPr"]:
            parent.removeChild(run)
    return doc.toxml(encoding="UTF-8")

_PARTS = re.compile(r"word/(document|header\d*|footer\d*|footnotes|endnotes)\.xml$")

def convert_file(path, direction, legacy_font="FM Abhaya", overrides=None):
    """Returns the path of the converted copy."""
    ext = os.path.splitext(path)[1].lower()
    if ext not in EXTS:
        raise ValueError("only .txt and .docx files can be converted")
    target = out_path(path, direction)
    if ext == ".txt":
        text = read_text(path)
        out = engine.convert_document(text, True, overrides) if direction == TO_LEGACY else reverse.to_unicode(text)
        with open(target, "w", encoding="utf-8-sig", newline="") as f:
            f.write(out)
        return target
    with zipfile.ZipFile(path) as src:
        items = [(i, src.read(i.filename)) for i in src.infolist()]
    items = [(i, convert_xml(d, direction, legacy_font, overrides=overrides) if _PARTS.match(i.filename) else d)
             for i, d in items]
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as dst:
        for info, data in items:
            dst.writestr(info, data)
    return target

def find_files(folder):
    return sorted(os.path.join(d, n) for d, _, names in os.walk(folder) for n in names
                  if n.lower().endswith(EXTS) and not n.startswith("~$")
                  and not re.search(r"-(legacy|unicode)(-\d+)?\.\w+$", n))
