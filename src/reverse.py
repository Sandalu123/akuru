"""Legacy (FM Abhaya family) -> Sinhala Unicode.

The table is built by running every Sinhala syllable through engine.to_legacy and inverting the
result, so the two directions cannot drift apart."""
import re
import engine
from legacy_data import VOWELS, LIGATURES

def _build():
    table = {}
    def add(uni, leg=None):
        leg = engine.to_legacy(uni) if leg is None else leg
        if leg and leg != uni:
            table.setdefault(leg, uni)          # first (simplest) spelling wins
    signs = ["", engine.HAL] + sorted(engine.SIGNS_ALL)
    cluster = engine.HAL + engine.ZWJ
    for mod in ("", cluster + "ර", cluster + "ය"):
        for sign in signs:
            for c in sorted(engine.CONS):
                add(c + mod + sign)
    for u in VOWELS:
        add(u)
    for u in LIGATURES:
        for sign in signs:
            add(u + sign)
    for u in ("ං", "ඃ"):
        add(u, engine.PLAIN[u])
    # the way the same letters are typed by hand: consonant key, then the vowel keys
    from legacy_data import BASE
    for c, key in BASE.items():
        add(c + engine.HAL, key + "a")
        for sign, code in engine.PLAIN.items():
            add(c + sign, key + code)
    for plain, code in engine.LEGACY_PUNCT.items():
        table.setdefault(code, plain)
    return table

_table = None
_max = 0
_WRAPPED = re.compile(re.escape(engine.WRAP_OPEN) + "(.*?)" + re.escape(engine.WRAP_CLOSE), re.S)

def _segment(s):
    out, i = [], 0
    while i < len(s):
        for n in range(min(_max, len(s) - i), 0, -1):
            hit = _table.get(s[i:i + n])
            if hit is not None:
                out.append(hit); i += n
                break
        else:
            out.append(s[i]); i += 1
    return "".join(out)

def typed(keys):
    """Unicode for keys typed on the FM / Wijesekara layout (no $*$ handling)."""
    global _table, _max
    if _table is None:
        _table = _build(); _max = max(map(len, _table))
    out = _segment(keys)
    # a vowel key still waiting for its consonant
    return out.replace("f", "\u0dd9") if keys.endswith("f") else out

def to_unicode(text):
    """Text inside $*$ ... $*$ is English and is passed through without the markers."""
    global _table, _max
    if _table is None:
        _table = _build(); _max = max(map(len, _table))
    parts = _WRAPPED.split(text)
    return "".join(p if i % 2 else _segment(p) for i, p in enumerate(parts))
