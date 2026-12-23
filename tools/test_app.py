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

print("app tests:", "OK" if not fails else "%d failed" % fails)
sys.exit(1 if fails else 0)
