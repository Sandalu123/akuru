"""Version/changelog helper.
  bump_version.py patch|minor|major|X.Y.Z   bump src/version.py and cut CHANGELOG [Unreleased]
  bump_version.py --current                 print current version
  bump_version.py --check TAG               fail unless TAG (vX.Y.Z) matches src/version.py
  bump_version.py --notes X.Y.Z             print that version's changelog section
"""
import datetime, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
VER = os.path.join(ROOT, "src", "version.py")
LOG = os.path.join(ROOT, "CHANGELOG.md")

def current():
    return re.search(r'__version__ = "([^"]+)"', open(VER, encoding="utf-8").read()).group(1)

def notes(v):
    m = re.search(r"^## \[%s\][^\n]*\n(.*?)(?=^## \[|\Z)" % re.escape(v), open(LOG, encoding="utf-8").read(), re.S | re.M)
    return m.group(1).strip() if m else ""

def bump(arg):
    cur = current()
    a, b, c = map(int, cur.split("."))
    new = {"major": "%d.0.0" % (a + 1), "minor": "%d.%d.0" % (a, b + 1), "patch": "%d.%d.%d" % (a, b, c + 1)}.get(arg, arg)
    if not re.fullmatch(r"\d+\.\d+\.\d+", new):
        sys.exit("bad version: " + new)
    log = open(LOG, encoding="utf-8").read()
    if "## [%s]" % new in log:
        sys.exit("CHANGELOG already has %s" % new)
    body = re.search(r"^## \[Unreleased\]\n(.*?)(?=^## \[)", log, re.S | re.M)
    if not body or not body.group(1).strip():
        sys.exit("CHANGELOG [Unreleased] is empty - describe the changes first")
    log = log.replace("## [Unreleased]\n", "## [Unreleased]\n\n## [%s] - %s\n" % (new, datetime.date.today().isoformat()), 1)
    open(LOG, "w", encoding="utf-8").write(log)
    s = open(VER, encoding="utf-8").read().replace('"%s"' % cur, '"%s"' % new)
    open(VER, "w", encoding="utf-8").write(s)
    print("%s -> %s\nNext: git commit -am \"Release v%s\" && git tag v%s && git push && git push origin v%s" % (cur, new, new, new, new))

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2: sys.exit(__doc__)
    if sys.argv[1] == "--current": print(current())
    elif sys.argv[1] == "--notes": print(notes(sys.argv[2]) or sys.exit("no notes for " + sys.argv[2]))
    elif sys.argv[1] == "--check":
        if sys.argv[2] != "v" + current(): sys.exit("tag %s does not match version %s" % (sys.argv[2], current()))
        if not notes(current()): sys.exit("no CHANGELOG section for " + current())
    else: bump(sys.argv[1])
