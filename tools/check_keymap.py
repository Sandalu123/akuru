import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import engine, keymap
bad = 0
for title, items in keymap.SECTIONS:
    for sinhala, keys in items:
        for k in keys:
            got = engine.transliterate(k)
            if got != sinhala:
                bad += 1
                print("MISMATCH", title, k, "->", got, "expected", sinhala)
print("keymap check:", "OK" if not bad else "%d mismatches" % bad)
sys.exit(1 if bad else 0)
