"""English meanings, offline once downloaded. The data is github.com/ipmanlk/OSDB; it has no licence file, so
Akuru does not ship it: each user fetches it from the source when they turn meanings on."""
import hashlib, json, os, threading, urllib.request

SOURCE = "https://raw.githubusercontent.com/ipmanlk/OSDB/65ddf649724d6f70817b492dc150f4a28c90c264/db/"
FILES = {"en2sn.json": "992c6053f5772ff8f369c23c4fd6574250f128e377df290ab25c0bec458f1b20",
         "sn2en.json": "e077fd004550595f4c9d2f50eef063ab1db26acac947c049b20bacc267aa15e2"}
SIZE_MB = 11

folder = None               # set by the app
_si, _en = {}, {}
_loaded = False
_lock = threading.Lock()

def available():
    return bool(folder) and all(os.path.exists(os.path.join(folder, n)) for n in FILES)

def download(timeout=60):
    """Fetch both files. Each is kept only if its SHA-256 matches."""
    os.makedirs(folder, exist_ok=True)
    for name, sha in FILES.items():
        req = urllib.request.Request(SOURCE + name, headers={"User-Agent": "Akuru"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read()
        if hashlib.sha256(data).hexdigest() != sha:
            raise ValueError("the download of %s does not match its expected checksum" % name)
        with open(os.path.join(folder, name), "wb") as f:
            f.write(data)

def _read(name):
    with open(os.path.join(folder, name), encoding="utf-8-sig") as f:
        return json.load(f)

def load():
    global _loaded
    with _lock:
        if _loaded or not available():
            return
        si, en = {}, {}
        def add(table, key, values):
            have = table.setdefault(key, [])
            have.extend(v for v in values if v and v not in have)
        for e in _read("sn2en.json"):
            add(si, e["word"].strip(), [d.strip() for d in e["definitions"]])
        for e in _read("en2sn.json"):
            word, defs = e["word"].strip(), [d.strip() for d in e["definitions"]]
            add(en, word.lower(), defs)
            for d in defs:
                add(si, d, [word])
        _si.clear(); _si.update(si); _en.clear(); _en.update(en)
        _loaded = True

def load_in_background():
    if not _loaded:
        threading.Thread(target=load, daemon=True).start()

def lookup(word, limit=4):
    """Meanings of a Sinhala or English word; empty until the data has loaded."""
    if not _loaded:
        return []
    word = word.strip()
    found = _en.get(word.lower()) if word.isascii() else _si.get(word)
    return (found or [])[:limit]
