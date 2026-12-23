"""Headless tests of app logic: keys are fed straight to the hook, nothing is typed for real."""
import ctypes, os, sys, tempfile
os.environ["APPDATA"] = tempfile.mkdtemp()
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import app, updates

typed = []
held = set()
def send(backspaces, text):
    del typed[len(typed) - backspaces:]
    typed.extend(text)
app.send = send
app.down = lambda vk: vk in held
app.overlay.show_badge = lambda mode: None
app.overlay.show_panel = lambda text: None
app.after_modifiers = lambda fn, *a: fn(*a)
app.focus_info = lambda: ("notepad.exe", "edit", 1)

def key(vk):
    k = app.KBD(vk=vk)
    return app.hook(0, 0x100, ctypes.addressof(k))

def type_(text):
    for ch in text:
        if ch == " ":
            if not key(0x20) == 1: typed.append(" ")
        else:
            key(ord(ch.upper()))

fails = 0
def check(name, got, want):
    global fails
    if got != want:
        fails += 1
        print("FAIL", name, repr(got), "!=", repr(want))

app.set_mode("unicode")
type_("ammaa")
check("unicode typing", "".join(typed), "අම්මා")

check("newer", updates.is_newer("v1.10.0", "1.9.0"), True)
check("same", updates.is_newer("v1.2.0", "1.2.0"), False)
check("junk tag", updates.is_newer("nightly", "1.2.0"), False)

want = {"ctrl": True, "alt": True, "shift": False, "win": False}
check("clip hotkey", app.hotkey_matches("ctrl+alt+v", 0x56, want), True)
check("other key", app.hotkey_matches("ctrl+alt+v", 0x43, want), False)

app.cfg["remember_per_app"] = True
app.last_app = ""
app.on_app_focus("a.exe"); app.set_mode("legacy")
app.on_app_focus("b.exe"); app.set_mode("off")
app.on_app_focus("a.exe")
check("per-app restore", app.cfg["mode"], "legacy")
app.on_app_focus("explorer.exe")
check("shell ignored", app.last_app, "a.exe")
app.cfg["remember_per_app"] = False

def fresh():
    del typed[:]
    app.reset_word()

fresh(); app.set_mode("unicode")
app.cfg["suggestions"] = True
type_("sixh")
check("suggestion offered", "සිංහල" in app.candidates, True)
want_word = app.candidates[0]
key(0x09)
check("tab accepts", "".join(typed), want_word)
app.cfg["suggestions"] = False

fresh()
type_("ammaa ")
app.fix_word(); check("fix -> legacy", "".join(typed), app.engine.to_legacy("අම්මා") + " ")
app.fix_word(); check("fix -> english", "".join(typed), "ammaa ")
app.fix_word(); check("fix -> back", "".join(typed), "අම්මා ")

fresh()
type_("ka"); app.mouse_hook(-1, 0, 0); app.reset_word()
check("click forgets the word", (app.buf, app.last_word), ("", None))

app.suggest.learn("පරීක්ෂණය"); app.suggest.save()
check("learned word saved", "පරීක්ෂණය" in open(app.WORDS_FILE, encoding="utf-8").read(), True)
app.suggest.forget()
check("forget", os.path.exists(app.WORDS_FILE), False)
check("hint", app.suggest.hints("k").startswith("ක a"), True)

app.cfg["layout"] = "wijesekara"; app.set_mode("unicode")
for keys, want_text in (("wïud", None), ("wuauD", None), ("ud,d", "මාලා"), ("flda", "කෝ"), (";a", "ත්")):
    if want_text:
        check("wijesekara " + keys, app.reverse.typed(keys), want_text)
check("kombuva waiting", app.reverse.typed("f"), "\u0dd9")
fresh()
app.typed_char = lambda vk, scan: chr(vk).lower()
for ch in "UD":
    key(ord(ch))
check("wijesekara typing", "".join(typed), "මා")
app.cfg["layout"] = "phonetic"

app.i18n.lang = "si"
check("translated", app.tr("Exit"), "පිටවන්න")
check("untranslated falls back", app.tr("zzz"), "zzz")
app.i18n.lang = "en"

import paths
check("normal config dir", paths.is_portable(), False)
exe_dir = tempfile.mkdtemp(); open(os.path.join(exe_dir, "portable"), "w").close()
real_exe = sys.executable
sys.frozen, sys.executable = True, os.path.join(exe_dir, "Akuru.exe")
check("portable config dir", paths.config_dir(), os.path.join(exe_dir, "AkuruData"))
del sys.frozen; sys.executable = real_exe
sys.path.insert(0, os.path.dirname(__file__))
import make_winget
files_ = make_winget.manifests("9.9.9", "AB")
check("winget url", "v9.9.9/Akuru-Setup-9.9.9.exe" in files_["Sandalu123.Akuru.installer.yaml"], True)

import hashlib, io
data = b"installer bytes"
def release(digest, url=updates.DOWNLOADS + "v9.0.0/Akuru-Setup-9.0.0.exe"):
    return {"tag_name": "v9.0.0", "assets": [{"name": "Akuru-Setup-9.0.0.exe", "browser_download_url": url, "digest": digest}]}
good = "sha256:" + hashlib.sha256(data).hexdigest()
check("asset without checksum", updates.installer_asset(release(None)), None)
check("asset from elsewhere", updates.installer_asset(release(good, "https://example.com/x.exe")), None)
updates._open = lambda url, timeout: io.BytesIO(data)
check("download verified", open(updates.download(updates.installer_asset(release(good))), "rb").read(), data)
try:
    updates.download(updates.installer_asset(release("sha256:" + "0" * 64)))
    check("bad checksum refused", "accepted", "refused")
except ValueError:
    pass
check("source run is not installed", updates.is_installed(), False)

opened, ran, quit_ = [], [], []
app.notify = lambda *a: None
app.webbrowser.open = opened.append
updates.run_installer = ran.append
app.quit_app = quit_.append
updates.latest = lambda: release(good)
app.check_updates()
check("update found", app.new_release["tag_name"], "v9.0.0")
app.update_now()
check("portable copy opens page", (opened, ran), ([updates.PAGE], []))
updates.is_installed = lambda: True
app.update_now()
check("installed copy runs installer and quits", (len(ran), len(quit_)), (1, 1))

top = app.suggest.lookup(app.engine.transliterate("sa"))
check("common words suggested", "\u0dc3\u0dc4" in top, True)
import time, meanings, json
t = time.perf_counter()
for _ in range(50):
    app.suggest.lookup(app.engine.transliterate("ka"))
check("lookup is fast enough for the keyboard hook", (time.perf_counter() - t) / 50 < 0.05, True)
meanings.folder = tempfile.mkdtemp()
check("not downloaded yet", meanings.available(), False)
def put(name, data):
    json.dump(data, open(os.path.join(meanings.folder, name), "w", encoding="utf-8"))
put("sn2en.json", [{"word": "අම්මා", "definitions": ["mum"]}])
put("en2sn.json", [{"word": "Mother", "definitions": ["අම්මා"]}])
meanings.load()
check("sinhala meaning", meanings.lookup("අම්මා"), ["mum", "Mother"])
check("english meaning", meanings.lookup("mother"), ["අම්මා"])
shown_panel = []
app.overlay.show_panel = shown_panel.append
fresh(); app.set_mode("unicode"); app.cfg["meanings"] = True
type_("ammaa")
check("meaning shown while typing", "mum" in shown_panel[-1], True)
app.cfg["meanings"] = False
import io, urllib.request
real = urllib.request.urlopen
urllib.request.urlopen = lambda *a, **k: io.BytesIO(b"tampered")
meanings.folder = tempfile.mkdtemp()
try:
    meanings.download(); check("bad download refused", "accepted", "refused")
except ValueError:
    check("nothing kept", meanings.available(), False)
urllib.request.urlopen = real

print("app tests:", "OK" if not fails else "%d failed" % fails)
sys.exit(1 if fails else 0)
