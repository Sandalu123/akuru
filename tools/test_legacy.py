"""Regression tests for legacy (FM Abhaya) output. Cases marked 'user' were confirmed by the user
against real FM Abhaya text; the rest are checked against helakuru.lk's converter."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import engine

CASES = [
    ("ammaa", "w\xefud"),                        # user
    ("harima", "y\xdfu"),                        # user: ර + ි is one glyph
    ("pereeraa", "fmf\xberd"),                   # user: රේ = f + ¾ (not f r a)
]
UNICODE_CASES = [
    ("පුඤ්ඤානන්ද", "mq[a[dkkao"),                # user: ඤ is '['
    ("අම්මා නම් වූ ඇය හරිම අගෙයි", "w\xefud k\xef jQ weh y\xdfu wf.hs"),   # user
    ("ක්‍යේ", "flHa"),                          # kombuva in front of the cluster
    ("ක්ෂේ", "lafIa"),
]
DOC_CASES = [   # converter window: English words wrapped in $*$ ... $*$
    ("cat", "$*$cat$*$"),
    ("(cat)", "$*$(cat)$*$"),
    ("cat dog", "$*$cat$*$ $*$dog$*$"),
    ("(cat dog)", "$*$(cat dog)$*$"),
    ("(cat (dog))", "$*$(cat (dog))$*$"),
    ("අම්මා cat", "w\xefud $*$cat$*$"),
    ("(අම්මා)", "^w\xefud&"),                   # bracket around Sinhala is not English
    ("(cat අම්මා)", "^$*$cat$*$ w\xefud&"),       # mixed: only the word is wrapped
    ("cat.", "$*$cat$*$'"),
]
bad = 0
for src, want in DOC_CASES:
    got = engine.convert_document(src)
    if got != want: bad += 1; print("FAIL doc", ascii(src), ascii(got), "want", ascii(want))
assert engine.convert_document("cat dog", wrap_english=False) == "cat dog"
for src, want in CASES:
    got = engine.to_legacy(engine.transliterate(src))
    if got != want: bad += 1; print("FAIL", src, ascii(got), "want", ascii(want))
for src, want in UNICODE_CASES:
    got = engine.to_legacy(src)
    if got != want: bad += 1; print("FAIL", src, ascii(got), "want", ascii(want))
print("legacy tests:", "OK" if not bad else "%d failed" % bad)
sys.exit(1 if bad else 0)
