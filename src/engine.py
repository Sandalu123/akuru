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

def _sign(C, base, sign, mark, mod, overrides, ra):
    """legacy text for consonant C (glyph `base`) with optional rakar/yansaya `mark` and vowel sign."""
    if sign == "":
        return base + mark
    if sign == "\u0dca":
        return HALF.get(C, base + "a")
    if sign in "ෙේෛොෝෞ":
        if mod == "":                     # plain consonant
            if sign == "ෙ": return "f" + base
            if sign == "ේ": return "f" + (HALF[C] if C in HALF and HALF[C] != base and not ra else base + "a")
            if sign == "ෛ": return "ff" + base
            return "f" + base + {"ො": "d", "ෝ": "da", "ෞ": "!"}[sign]
        if ra or mod == "Y":              # quirky placement: consonant, f, mark
            if sign == "ේ" and not ra: return base + "f" + mark + "a"
            if sign == "ෞ" and not ra: return base + "f" + mark + "!"
            if ra:
                return base + "f" + mark + {"ෙ": "", "ේ": "a", "ෛ": "", "ො": "d", "ෝ": "da", "ෞ": "!"}[sign]
            return "f" + base + mark + {"ෙ": "", "ෛ": "", "ො": "d", "ෝ": "da", "ෞ": "!"}[sign]
        # rakaransaya
        if sign == "ේ":
            return "f" + ((HALF[C] + mark) if C in RAKA_E_MERGE else (base + mark + "a"))
        return ("ff" if sign == "ෛ" else "f") + base + mark + {"ෙ": "", "ෛ": "", "ො": "d", "ෝ": "da", "ෞ": "!"}[sign]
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
            out.append(LIGATURES[hit]); i += len(hit); continue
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
