"""Opens every window the way the app does (splash first) and checks that it actually works.
Catches Tk objects crossing threads, which unit tests of the logic cannot see."""
import json, os, sys, tempfile, threading
os.environ["APPDATA"] = tempfile.mkdtemp()
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import app, overlay, meanings, helpdlg

def on_ui(fn):
    """Run fn(root) on the UI thread and return its result."""
    done, box = threading.Event(), {}
    def run(root):
        try: box["value"] = fn(root)
        except Exception as ex: box["error"] = ex
        done.set()
    overlay.post(run)
    if not done.wait(20):
        raise TimeoutError("the UI thread is stuck")
    if "error" in box:
        raise box["error"]
    return box["value"]

def widgets(w, cls):
    for c in w.winfo_children():
        if c.winfo_class() == cls: yield c
        yield from widgets(c, cls)

fails = 0
def check(name, ok):
    global fails
    if not ok:
        fails += 1
        print("FAIL", name)

app.set_autostart = lambda on: None       # do not touch the real registry
os.makedirs(app.CFG_DIR, exist_ok=True)
meanings.folder = tempfile.mkdtemp()
for name, data in (("sn2en.json", [{"word": "අම්මා", "definitions": ["mother"]}]), ("en2sn.json", [])):
    json.dump(data, open(os.path.join(meanings.folder, name), "w", encoding="utf-8"))

import ctypes, ctypes.wintypes as wt, time
user32 = ctypes.windll.user32
user32.GetForegroundWindow.restype = wt.HWND
user32.GetWindow.restype = wt.HWND
user32.GetWindow.argtypes = [wt.HWND, wt.UINT]
ENUM = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

def taskbar_windows():
    """Windows of this process that Windows would give a taskbar button."""
    found = []
    def each(h, _):
        pid = wt.DWORD(); user32.GetWindowThreadProcessId(wt.HWND(h), ctypes.byref(pid))
        if pid.value == os.getpid() and user32.IsWindowVisible(wt.HWND(h)):
            ex = user32.GetWindowLongW(wt.HWND(h), -20)
            owned = user32.GetWindow(h, 4)
            if ex & 0x40000 or not (ex & 0x80 or owned):
                found.append(h)
        return True
    user32.EnumWindows(ENUM(each), 0)
    return found

# pop-ups must never show on the taskbar, not even for a moment
seen, watching = set(), threading.Event()
def watch():
    while not watching.is_set():
        seen.update(taskbar_windows()); time.sleep(0.002)
watcher = threading.Thread(target=watch); watcher.start()
overlay.prepare()
overlay.show_splash(app.main_image(), "test", 300)
on_ui(lambda root: None); time.sleep(0.6)
before = user32.GetForegroundWindow()
for n in range(3):
    overlay.show_badge("unicode"); overlay.show_panel("Tab  word %d" % n); time.sleep(0.2)
    check("pop-up does not take focus", user32.GetForegroundWindow() == before)
    overlay.show_panel(""); time.sleep(0.1)
overlay.show_panel("Tab  a fairly long line of suggestions and meanings")
time.sleep(0.3)
def inside(root):
    root.update()
    w = overlay._panel.win
    x, y = overlay.on_screen(10 ** 5, 10 ** 5, w.winfo_width(), w.winfo_height())
    far = overlay.on_screen(10 ** 5, 10 ** 5, 0, 0)
    return x + w.winfo_width() <= far[0] and y + w.winfo_height() <= far[1]
check("pop-up stays on the screen", on_ui(inside))
overlay.show_panel("")
watching.set(); watcher.join()
check("no pop-up on the taskbar (%d seen)" % len(seen), not seen)
on_ui(lambda root: None)

for theme_name in ("light", "dark", "light"):
    app.theme.mode = theme_name
    app.options_dialog(); app.show_help(); app.show_converter(); app.show_about(); app.show_tutorial()
    app.dictdlg.open_dictionary(app.main_image, app.to_uni)
    opened = on_ui(lambda root: sorted(helpdlg._open))
    check("all windows open (%s)" % theme_name,
          opened == ["about", "converter", "dictionary", "help", "options", "tutorial"])
    if theme_name != "light" or app.cfg.get("_checked"):
        on_ui(lambda root: [w.destroy() for w in list(helpdlg._open.values())])
        continue
    app.cfg["_checked"] = True

    values = on_ui(lambda root: [e.get() for c in ("TEntry", "TCombobox") for e in widgets(helpdlg._open["options"], c)])
    check("options fields are filled", app.cfg["hotkey"] in values and app.cfg["legacy_font"] in values)
    height = on_ui(lambda root: (root.update(), helpdlg._open["options"].winfo_reqheight())[1])
    check("options window fits a small screen (%d px)" % height, height <= 640)

    def search(root):
        d = helpdlg._open["dictionary"]
        next(widgets(d, "TEntry")).insert(0, "ammaa")
        root.update()
        return next(widgets(d, "Text")).get("1.0", "end")
    check("dictionary search answers", "mother" in on_ui(search))

    def convert(root):
        src, dst = list(widgets(helpdlg._open["converter"], "Text"))[:2]
        src.insert("1.0", "අම්මා"); root.update(); root.update()
        return dst.get("1.0", "end").strip()
    check("converter converts as you type", on_ui(convert) == app.engine.to_legacy("අම්මා"))

    def save(root):
        o = helpdlg._open["options"]
        next(b for b in widgets(o, "TButton") if str(b.cget("text")) == "Save").invoke()
        root.update()
        return o.winfo_exists()
    check("options save closes the window", not on_ui(save))
    check("settings written", json.load(open(app.CFG, encoding="utf-8"))["hotkey"] == app.cfg["hotkey"])
    on_ui(lambda root: [w.destroy() for w in list(helpdlg._open.values())])

log = overlay.log_path
if log and os.path.exists(log):
    check("no errors on the UI thread", False)
    print(open(log, encoding="utf-8").read())
print("ui tests:", "OK" if not fails else "%d failed" % fails)
sys.stdout.flush()
os._exit(1 if fails else 0)
