"""Phonetic (Helakuru style) -> Sinhala Unicode, plus Unicode -> legacy font conversion."""
ZWJ = "‍"
HAL = "්"

CONSONANTS = {
    "k": "ක", "kh": "ඛ", "g": "ග", "gh": "ඝ", "c": "ච", "ch": "ච", "chh": "ඡ", "j": "ජ",
    "t": "ට", "T": "ඨ", "d": "ඩ", "D": "ඪ", "th": "ත", "thh": "ථ", "dh": "ද", "q": "ද",
    "dhh": "ධ", "n": "න", "N": "ණ", "p": "ප", "ph": "ඵ", "b": "බ", "bh": "භ", "m": "ම",
    "y": "ය", "r": "ර", "l": "ල", "L": "ළ", "w": "ව", "v": "ව", "s": "ස", "sh": "ශ",
    "S": "ෂ", "Sh": "ෂ", "h": "හ", "f": "ෆ", "B": "ඹ",
    "zg": "ඟ", "zj": "ඦ", "zd": "ඬ", "zdh": "ඳ", "zq": "ඳ", "zk": "ඤ", "zh": "ඥ",
    "X": "ඞ",
}
# vowel after consonant -> sign ("" = inherent a). Longest first at match time.
SIGNS = {
    "a": "", "aa": "ා", "A": "ැ", "Aa": "ෑ", "AA": "ෑ", "i": "ි", "ii": "ී",
    "u": "ු", "uu": "ූ", "ru": "ෘ", "ruu": "ෲ", "e": "ෙ", "ee": "ේ", "ai": "ෛ",
    "o": "ො", "oo": "ෝ", "au": "ෞ", "ou": "ෞ",
}
INDEP = {
    "a": "අ", "aa": "ආ", "A": "ඇ", "Aa": "ඈ", "AA": "ඈ", "i": "ඉ", "ii": "ඊ",
    "u": "උ", "uu": "ඌ", "R": "ඍ", "Ru": "ඎ", "e": "එ", "ee": "ඒ", "ai": "ඓ",
    "o": "ඔ", "oo": "ඕ", "au": "ඖ", "ou": "ඖ",
}
MISC = {"x": "ං", "H": "ඃ", "zn": "ං"}

def _longest(table, s, i):
    for n in (3, 2, 1):
        k = s[i:i + n]
        if len(k) == n and k in table:
            return k
    return None

def transliterate(s: str) -> str:
    out, i = [], 0
    while i < len(s):
        ck = _longest(CONSONANTS, s, i)
        if ck:
            i += len(ck)
            base = CONSONANTS[ck]
            # rakaransaya / yansaya (kra, kya) but not kru (ෘ)
            if i < len(s) and s[i] in "ry" and not s.startswith("ru", i) and ck not in ("y", "r") \
                    and (s[i] == "y" or True):
                # only if followed by something that makes sense as a cluster
                base += HAL + ZWJ + CONSONANTS[s[i]]
                i += 1
            vk = _longest(SIGNS, s, i)
            if vk:
                i += len(vk)
                out.append(base + SIGNS[vk])
            else:
                out.append(base + HAL)
            continue
        vk = _longest(INDEP, s, i)
        if vk:
            i += len(vk)
            out.append(INDEP[vk])
            continue
        mk = _longest(MISC, s, i)
        if mk:
            i += len(mk)
            out.append(MISC[mk])
            continue
        out.append(s[i]); i += 1
    return "".join(out)


# ---------------- legacy (FM Abhaya / Malithi family) ----------------
from legacy_data import BASE, HALF, PRE, VOWELS, LIGATURES, RAKA_GLYPH, RAKA_PRE, RAKA_E_MERGE

PLAIN = {"ා": "d", "ැ": "e", "ෑ": "E", "ි": "s", "ී": "S", "ු": "q", "ූ": "Q", "ෘ": "D", "ෲ": "DD",
         "ං": "x", "ඃ": "#"}
CONS = set(BASE)
SIGNS_ALL = set(PLAIN) | {"ෙ", "ේ", "ෛ", "ො", "ෝ", "ෞ"}

_SUFFIX = {"ෙ": "", "ේ": "", "ෛ": "", "ො": "d", "ෝ": "da", "ෞ": "!"}

def _sign(C, base, sign, mark, mod, overrides, ra):
    """legacy text for consonant C (glyph `base`) with optional rakar/yansaya `mark` and vowel sign.
    The prefix vowel (kombuva) always goes in front of the whole ZWJ cluster."""
    if sign == "":
        return base + mark
    if sign == "\u0dca":
        return HALF.get(C, base + "a")
    if sign in _SUFFIX:
        pre = "ff" if sign == "ෛ" else "f"
        if sign == "ේ":
            if C in HALF and HALF[C] != BASE[C] and mod != "Y":
                return pre + HALF[C] + mark          # single glyph consonant+hal, e.g. f + ¾ for රේ
            return pre + base + mark + "a"
        return pre + base + mark + _SUFFIX[sign]
    code = PLAIN.get(sign, "")
    if mod == "" and (C + sign) in PRE:
        return PRE[C + sign]
    if mod == "R" and (C + sign) in RAKA_PRE:
        return PRE[C + sign] + mark
    return base + mark + code

def to_legacy(u: str, overrides=None) -> str:
    ov = overrides or {}
    out, i, n = [], 0, len(u)
    while i < n:
        ch = u[i]
        # ligatures
        hit = next((k for k in LIGATURES if u.startswith(k, i)), None)
        if hit:
            i += len(hit)
            lig = LIGATURES[hit]
            if hit == "ක්‍ෂ" and i < n and u[i] in SIGNS_ALL:
                lig = _sign("ක", lig, u[i], "", "R", ov, False)   # prefix vowels wrap the ligature
                i += 1
            out.append(lig); continue
        if ch in CONS:
            start, C, base = i, ch, BASE[ch]
            i += 1
            mod, mark = "", ""
            ra = (C == "ර")
            if u.startswith(HAL + ZWJ, i) and i + 2 < n and u[i + 2] in "රය":
                tgt = u[i + 2]
                i += 3
                if C == "ර" and tgt == "ය":      # repaya over ය
                    C, base, mod, mark = "ය", "h", "Y", "\u2013"
                elif tgt == "ර":
                    mod, mark = "R", ("\u2013" if C == "ර" else "%")
                    if C in RAKA_GLYPH:
                        base, mark = RAKA_GLYPH[C], ""
                else:
                    mod, mark = "Y", "H"
            sign = ""
            if i < n and (u[i] == HAL or u[i] in SIGNS_ALL):
                sign = u[i]; i += 1
            tail = ""
            if sign not in ("", HAL) and sign not in "ංඃ":
                while i < n and u[i] in "ංඃ":
                    tail += PLAIN[u[i]]; i += 1
            if sign in "ංඃ" and sign:
                tail, sign = PLAIN[sign], ""
            piece = _sign(C, base, sign, mark, mod, ov, ra) + tail
            piece = ov.get(u[start:i], piece)
            out.append(piece)
            continue
        out.append(ov.get(ch, VOWELS.get(ch, ch)))
        i += 1
    return "".join(out)


# ---------------------------------------------------------------------------------------------
# Whole-document Unicode -> legacy conversion (used by the converter window)
# ---------------------------------------------------------------------------------------------
import re

def _cp(c): return bytes([c]).decode("cp1252")

# In FM fonts the ASCII punctuation keys show Sinhala letters; these are the glyph codes that draw real punctuation.
LEGACY_PUNCT = {",": _cp(0x22), ".": _cp(0x27), ":": _cp(0x28), ";": _cp(0xA6), "(": _cp(0x5E), ")": _cp(0x26),
                "?": _cp(0x40), "!": _cp(0xE6), "'": "z", "/": _cp(0x24), "%": _cp(0x5D), "*": _cp(0x29),
                "=": _cp(0x7D), "{": _cp(0x99), "}": _cp(0x9A), "+": _cp(0xAC), '"': "—"}

WRAP_OPEN, WRAP_CLOSE = "$*$", "$*$"
_ENGLISH_WORD = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:['’\-][A-Za-z0-9]+)*")
_PAIRS = {"(": ")", "[": "]", "{": "}"}
_SINHALA = re.compile("[඀-෿]")

def _matching_close(text, i):
    """index of the bracket closing text[i], or -1 (brackets of any kind must nest properly)"""
    stack = []
    for j in range(i, len(text)):
        ch = text[j]
        if ch in _PAIRS:
            stack.append(_PAIRS[ch])
        elif ch in _PAIRS.values():
            if not stack or stack.pop() != ch:
                return -1
            if not stack:
                return j
    return -1

def convert_document(text, wrap_english=True, overrides=None):
    """Convert Unicode Sinhala text to legacy (FM) text.
    English words are wrapped:  cat -> $*$cat$*$ ; cat dog -> $*$cat$*$ $*$dog$*$.
    A bracketed group that holds English (and no Sinhala) is one English unit: (cat dog) -> $*$(cat dog)$*$."""
    out, buf = [], []

    def flush():
        if buf:
            out.append(to_legacy("".join(buf), overrides)); buf.clear()

    def english(s):
        flush()
        out.append(WRAP_OPEN + s + WRAP_CLOSE if wrap_english else s)

    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if wrap_english and ch in _PAIRS:
            j = _matching_close(text, i)
            if j > 0:
                group = text[i:j + 1]
                if re.search("[A-Za-z]", group) and not _SINHALA.search(group):
                    english(group); i = j + 1; continue
        m = _ENGLISH_WORD.match(text, i) if ch.isascii() and ch.isalpha() else None
        if m:
            english(m.group()); i = m.end(); continue
        if ch in LEGACY_PUNCT:
            flush(); out.append(LEGACY_PUNCT[ch])
        else:
            buf.append(ch)
        i += 1
    flush()
    return "".join(out)
