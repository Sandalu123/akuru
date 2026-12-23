"""Unicode -> legacy -> Unicode must give back the original text."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import engine, reverse, keymap

fails = 0
def check(u, got):
    global fails
    if got != u:
        fails += 1
        if fails <= 25: print("FAIL", ascii(u), "->", ascii(got))

SENTENCES = ["අම්මා නම් වූ ඇය හරිම අගෙයි", "පුඤ්ඤානන්ද", "ක්‍යේ", "ක්ෂේ", "පෙරේරා", "ශ්‍රී ලංකාව", "විද්‍යාලය", "කාර්යාලය",
             "ඔහු, ගියේ; කොහේද? (නිවසට) අපි: හරි!", "මම 2026 දී පැමිණියෙමි."]
for s in SENTENCES:
    check(s, reverse.to_unicode(engine.convert_document(s)))
for w in keymap.EXAMPLES:
    u = engine.transliterate(w)
    check(u, reverse.to_unicode(engine.to_legacy(u)))
for c in engine.CONSONANTS:
    for v in engine.SIGNS:
        u = engine.transliterate(c + v)
        check(u, reverse.to_unicode(engine.to_legacy(u)))
mixed = "මම Windows (cat dog) භාවිතා කරමි"
check(mixed, reverse.to_unicode(engine.convert_document(mixed)))

print("reverse tests:", "OK" if not fails else "%d failed" % fails)
sys.exit(1 if fails else 0)
