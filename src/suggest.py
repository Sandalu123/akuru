"""Word suggestions (a small built-in list plus words you type, kept on this PC) and key hints."""
import json, os
import engine

# common words, written phonetically so the list stays readable
SEED = """mama oyaa api eyaa ohu eya mee oee kohomadha kohedha kiyala kiyanna karanna karanavaa giyaa yanavaa
enavaa aavaa hoDHai naehae ovu mokakdha mokadha kavudha kiiyadha adha heta iiyee dhaen passee issara gedhara
paasala vaeda amma thaaththa ayyaa akkaa malli nangi yaaluvaa lankaava sinhala bhaashaava aayuboovan
sthuthiyi karuNaakara samaavenna potha pusthakaya vidyaalaya kaaryaalaya vishvavidyaalaya rajaya janathaava
lokaya raTa nagaraya gama dhavasa sathiya maasaya avurudhdha velaava udhee havasa raeee kanna bonna balanna
ahanna dhenna ganna liyanna iganaganna puLuvan baehae oonee epaa thiyenavaa innavaa venavaa vunaa karuNu
lassana loku podi aluth paraNa hoNdha naraka vaedi adu samaga saha nisaa hindhaa namuth ethakota
""".split()

_words = {}       # unicode word -> times used
_dirty = 0
_path = None

def load(path):
    global _words, _path
    _path = path
    _words = {engine.transliterate(w): 0 for w in SEED}
    try:
        _words.update(json.load(open(path, encoding="utf-8")))
    except Exception:
        pass

def learn(word):
    global _dirty
    if len(word) < 2 or not all("\u0d80" <= c <= "\u0dff" or c == "\u200d" for c in word) or word.endswith(engine.HAL) and len(word) < 3:
        return
    _words[word] = _words.get(word, 0) + 1
    _dirty += 1
    if _dirty >= 20:
        save()

def save():
    global _dirty
    if _path and _dirty:
        try:
            os.makedirs(os.path.dirname(_path), exist_ok=True)
            json.dump({w: n for w, n in _words.items() if n}, open(_path, "w", encoding="utf-8"), ensure_ascii=False)
            _dirty = 0
        except OSError:
            pass

def forget():
    """Delete everything learned."""
    global _words, _dirty
    _words = {engine.transliterate(w): 0 for w in SEED}
    _dirty = 0
    if _path and os.path.exists(_path):
        os.remove(_path)

def lookup(typed, limit=5):
    """Words that continue what has been typed (Unicode), most used first."""
    prefix = typed[:-1] if typed.endswith(engine.HAL) else typed
    if len(prefix) < 1:
        return []
    hits = [w for w in _words if w.startswith(prefix) and w != typed]
    return sorted(hits, key=lambda w: (-_words[w], len(w), w))[:limit]

def hints(roman):
    """How the vowel keys continue the consonant just typed, or "" if there is none."""
    for n in (3, 2, 1):
        key = roman[-n:]
        if len(key) == n and key in engine.CONSONANTS:
            return "   ".join("%s %s" % (engine.transliterate(key + v), v)
                              for v in ("a", "aa", "A", "i", "ii", "u", "uu", "e", "ee", "o", "oo"))
    return ""
