"""Word suggestions (a common-word list plus words you type, kept on this PC) and key hints."""
import bisect, gzip, heapq, json, os, sys
import engine

_rank = {}        # word -> position in the frequency list (0 = most common)
_sorted = []      # every known word, sorted, for prefix search
_used = {}        # word -> times you typed it
_dirty = 0
_path = None

def _list_file():
    base = getattr(sys, "_MEIPASS", None) or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    return os.path.join(base, "assets", "dict", "words.txt.gz")

def _common_words():
    try:
        with gzip.open(_list_file(), "rt", encoding="utf-8") as f:
            return f.read().split("\n")
    except OSError:
        return []

def load(path):
    global _path
    _path = path
    _reset()
    try:
        for w, n in json.load(open(path, encoding="utf-8")).items():
            _add(w)
            _used[w] = n
    except Exception:
        pass

def _reset():
    global _rank, _sorted, _used, _dirty
    _rank = {w: i for i, w in enumerate(_common_words())}
    _sorted = sorted(_rank)
    _used, _dirty = {}, 0

def _add(word):
    i = bisect.bisect_left(_sorted, word)
    if i == len(_sorted) or _sorted[i] != word:
        _sorted.insert(i, word)

def learn(word):
    global _dirty
    if len(word) < 2 or not all("\u0d80" <= c <= "\u0dff" or c == "\u200d" for c in word) or word.endswith(engine.HAL) and len(word) < 3:
        return
    _add(word)
    _used[word] = _used.get(word, 0) + 1
    _dirty += 1
    if _dirty >= 20:
        save()

def save():
    global _dirty
    if _path and _dirty:
        try:
            os.makedirs(os.path.dirname(_path), exist_ok=True)
            json.dump(_used, open(_path, "w", encoding="utf-8"), ensure_ascii=False)
            _dirty = 0
        except OSError:
            pass

def forget():
    """Delete everything learned."""
    _reset()
    if _path and os.path.exists(_path):
        os.remove(_path)

def lookup(typed, limit=5):
    """Words that continue what has been typed (Unicode): yours first, then the most common."""
    prefix = typed[:-1] if typed.endswith(engine.HAL) else typed
    if not prefix:
        return []
    lo = bisect.bisect_left(_sorted, prefix)
    hi = bisect.bisect_left(_sorted, prefix + "\uffff")
    rare = len(_rank)
    return heapq.nsmallest(limit, (w for w in _sorted[lo:hi] if w != typed),
                           key=lambda w: (-_used.get(w, 0), _rank.get(w, rare), len(w), w))

def hints(roman):
    """How the vowel keys continue the consonant just typed, or "" if there is none."""
    for n in (3, 2, 1):
        key = roman[-n:]
        if len(key) == n and key in engine.CONSONANTS:
            return "   ".join("%s %s" % (engine.transliterate(key + v), v)
                              for v in ("a", "aa", "A", "i", "ii", "u", "uu", "e", "ee", "o", "oo"))
    return ""
