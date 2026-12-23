import ctypes, json, os, sys, threading, ctypes.wintypes as wt
import tkinter as tk
from tkinter import ttk, messagebox
import pystray
from PIL import Image, ImageDraw, ImageFont
import engine, icons, helpdlg, convdlg, overlay, updates, winclip, reverse, suggest, theme, i18n, tutorial, paths, meanings, dictdlg
from i18n import tr
import time, webbrowser
from tkinter import filedialog
from PIL import ImageTk
from version import __version__ as VERSION

APP = "Akuru"
_APPDATA = os.environ.get("APPDATA", ".")
CFG_DIR = paths.config_dir(APP)
_OLD_DIR = os.path.join(_APPDATA, "SinhalaTyper")   # pre-rename settings folder
if not paths.is_portable() and not os.path.exists(CFG_DIR) and os.path.isdir(_OLD_DIR):
    import shutil
    try: shutil.copytree(_OLD_DIR, CFG_DIR)
    except Exception: pass
CFG = os.path.join(CFG_DIR, "settings.json")
LEGACY_FILE = os.path.join(CFG_DIR, "legacy_map.json")
DEFAULTS = {"mode": "unicode", "hotkey": "ctrl+alt+space", "start_mode": "unicode",
            "autostart": False, "legacy_font": "FM Abhaya", "icons": {},
            "modes": {"unicode": True, "legacy": True, "smart": True, "off": True},
            # exe -> which Sinhala mode to use on the page, and the focused-window classes that count as "the page"
            # (empty list = anything that is not a plain input box)
            "smart_rules": {"winword.exe": {"mode": "unicode", "classes": ["_WwG"]},
                            "coreldrw.exe": {"mode": "legacy", "classes": []}},
            "meanings": False, "show_splash": True, "show_indicator": True, "check_updates": True, "clip_hotkey": "ctrl+alt+v", "clip_back_hotkey": "ctrl+alt+u",
            "remember_per_app": False, "suggestions": False, "key_hints": False, "fix_hotkey": "ctrl+alt+z",
            "layout": "phonetic", "theme": "system", "language": "en", "tutorial_seen": False, "app_modes": {}}
MODES = ["unicode", "legacy", "smart", "off"]
LABEL = {"unicode": "Sinhala Unicode", "legacy": "Sinhala Legacy font", "smart": "Smart (Word / CorelDRAW page only)",
         "off": "English (off)"}

def load():
    cfg = dict(DEFAULTS)
    try:
        cfg.update(json.load(open(CFG, encoding="utf-8")))
    except Exception:
        pass
    return cfg

def save():
    os.makedirs(CFG_DIR, exist_ok=True)
    json.dump(cfg, open(CFG, "w", encoding="utf-8"), indent=2)

cfg = load()
cfg["modes"] = {**DEFAULTS["modes"], **cfg.get("modes", {})}
WORDS_FILE = os.path.join(CFG_DIR, "words.json")
suggest.load(WORDS_FILE)
meanings.folder = os.path.join(CFG_DIR, "dictionary")
if cfg["meanings"]:
    meanings.load_in_background()
theme.mode, i18n.lang = cfg["theme"], cfg["language"]
def enabled():
    return [m for m in MODES if cfg["modes"].get(m, True)] or ["off"]
cfg["mode"] = cfg["start_mode"] if cfg["start_mode"] in enabled() else enabled()[0]
legacy_table = None
if os.path.exists(LEGACY_FILE):
    try:
        legacy_table = json.load(open(LEGACY_FILE, encoding="utf-8"))
    except Exception:
        pass

# ---------------- Win32 ----------------
user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
ULONG_PTR = ctypes.c_size_t
class KBD(ctypes.Structure):
    _fields_ = [("vk", wt.DWORD), ("scan", wt.DWORD), ("flags", wt.DWORD), ("time", wt.DWORD), ("extra", ULONG_PTR)]
class KI(ctypes.Structure):
    _fields_ = [("wVk", wt.WORD), ("wScan", wt.WORD), ("dwFlags", wt.DWORD), ("time", wt.DWORD), ("dwExtraInfo", ULONG_PTR)]
class MI(ctypes.Structure):
    _fields_ = [("dx", wt.LONG), ("dy", wt.LONG), ("d", wt.DWORD), ("f", wt.DWORD), ("t", wt.DWORD), ("e", ULONG_PTR)]
class INP(ctypes.Structure):
    class _U(ctypes.Union):
        _fields_ = [("ki", KI), ("mi", MI)]
    _anonymous_ = ("u",)
    _fields_ = [("type", wt.DWORD), ("u", _U)]
HOOKPROC = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, ctypes.c_int, wt.WPARAM, wt.LPARAM)
user32.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC, wt.HINSTANCE, wt.DWORD]
user32.SetWindowsHookExW.restype = wt.HHOOK
user32.CallNextHookEx.argtypes = [wt.HHOOK, ctypes.c_int, wt.WPARAM, wt.LPARAM]
user32.CallNextHookEx.restype = ctypes.c_ssize_t
kernel32.GetModuleHandleW.restype = wt.HMODULE
kernel32.GetModuleHandleW.argtypes = [wt.LPCWSTR]
user32.GetMessageW.argtypes = [ctypes.POINTER(wt.MSG), wt.HWND, wt.UINT, wt.UINT]
user32.GetForegroundWindow.restype = wt.HWND
user32.GetKeyboardLayout.restype = ctypes.c_void_p
user32.ToUnicodeEx.argtypes = [wt.UINT, wt.UINT, ctypes.c_void_p, wt.LPWSTR, ctypes.c_int, wt.UINT, ctypes.c_void_p]
user32.SendInput.argtypes = [wt.UINT, ctypes.POINTER(INP), ctypes.c_int]

def send(backspaces, text):
    ev = []
    def key(vk, scan, flags):
        i = INP(); i.type = 1
        i.ki = KI(vk, scan, flags, 0, MAGIC); ev.append(i)
    for _ in range(backspaces):
        key(0x08, 0, 0); key(0x08, 0, 2)
    for ch in text:
        b = ch.encode("utf-16-le")
        for k in range(0, len(b), 2):
            u = b[k] | (b[k + 1] << 8)
            key(0, u, 0x4); key(0, u, 0x4 | 0x2)
    if ev:
        arr = (INP * len(ev))(*ev)
        user32.SendInput(len(ev), arr, ctypes.sizeof(INP))

def down(vk):
    return user32.GetAsyncKeyState(vk) & 0x8000

def parse_hotkey(s):
    parts = [p.strip().lower() for p in s.split("+") if p.strip()]
    return set(p for p in parts[:-1]), parts[-1] if parts else ""

KEYVK = {"space": 0x20, "tab": 0x09, "`": 0xC0, "f1": 0x70, "f2": 0x71, "f3": 0x72, "f4": 0x73, "f5": 0x74,
         "f6": 0x75, "f7": 0x76, "f8": 0x77, "f9": 0x78, "f10": 0x79, "f11": 0x7A, "f12": 0x7B}
def key_vk(name):
    if name in KEYVK: return KEYVK[name]
    if len(name) == 1 and name.isalnum(): return ord(name.upper())
    return 0

class GTI(ctypes.Structure):
    _fields_ = [("cbSize", wt.DWORD), ("flags", wt.DWORD), ("hwndActive", wt.HWND), ("hwndFocus", wt.HWND),
                ("hwndCapture", wt.HWND), ("hwndMenuOwner", wt.HWND), ("hwndMoveSize", wt.HWND),
                ("hwndCaret", wt.HWND), ("rcCaret", wt.RECT)]
user32.GetGUIThreadInfo.argtypes = [wt.DWORD, ctypes.POINTER(GTI)]
user32.GetClassNameW.argtypes = [wt.HWND, wt.LPWSTR, ctypes.c_int]
user32.GetWindowThreadProcessId.argtypes = [wt.HWND, ctypes.POINTER(wt.DWORD)]
kernel32.OpenProcess.restype = wt.HANDLE
kernel32.QueryFullProcessImageNameW.argtypes = [wt.HANDLE, wt.DWORD, wt.LPWSTR, ctypes.POINTER(wt.DWORD)]
_exe_cache = {}
EDITLIKE = {"edit", "combobox", "comboboxex32", "combolbox", "richedit20w", "richedit50w", "richedit20a",
            "systreeview32", "syslistview32", "button", "static", "msctls_trackbar32", "scrollbar"}

def focus_info():
    """(exe name lower, focused window class, focused hwnd) of the foreground app."""
    g = GTI(); g.cbSize = ctypes.sizeof(GTI)
    fg = user32.GetForegroundWindow()
    if not fg: return "", "", 0
    pid = wt.DWORD(); tid = user32.GetWindowThreadProcessId(fg, ctypes.byref(pid))
    user32.GetGUIThreadInfo(tid, ctypes.byref(g))
    hw = g.hwndFocus or fg
    cb = ctypes.create_unicode_buffer(128); user32.GetClassNameW(hw, cb, 128)
    exe = _exe_cache.get(pid.value)
    if exe is None:
        exe = ""
        h = kernel32.OpenProcess(0x1000, False, pid.value)
        if h:
            n = wt.DWORD(520); b = ctypes.create_unicode_buffer(520)
            if kernel32.QueryFullProcessImageNameW(h, 0, b, ctypes.byref(n)): exe = os.path.basename(b.value).lower()
            kernel32.CloseHandle(h)
        _exe_cache[pid.value] = exe
    return exe, cb.value, hw

def effective_mode():
    m = cfg["mode"]
    if m != "smart": return m, 0
    exe, cls, hw = focus_info()
    rule = cfg["smart_rules"].get(exe)
    if not rule: return "off", hw
    cl = [c.lower() for c in rule.get("classes", [])]
    on_page = (cls.lower() in cl) if cl else (cls.lower() not in EDITLIKE)
    return (rule.get("mode", "unicode") if on_page else "off"), hw

MAGIC = 0x53494E48

PUNCT = engine.LEGACY_PUNCT   # ASCII punctuation -> glyph codes that draw real punctuation in FM fonts

def typed_char(vk, scan):
    st = (ctypes.c_ubyte * 256)()
    user32.GetKeyboardState(st)
    for m in (0x10, 0x14):
        st[m] = 0x80 if down(m) else (st[m] & 1)
    out = ctypes.create_unicode_buffer(8)
    n = user32.ToUnicodeEx(vk, scan, st, out, 8, 4, user32.GetKeyboardLayout(0))
    return out.value if n == 1 else ""

buf = ""        # roman letters typed in current word
shown = ""      # what we've emitted for it
last_hwnd = 0

eff = "off"
def to_uni(typed_keys):
    if cfg["layout"] == "wijesekara":
        return reverse.typed(typed_keys)
    return engine.transliterate(typed_keys)

def out_text(roman):
    u = to_uni(roman)
    return engine.to_legacy(u, legacy_table) if eff == "legacy" else u

last_app = ""   # last real program in the foreground (not the taskbar or ourselves)
SHELL = {"explorer.exe", "shellexperiencehost.exe", "searchhost.exe", "startmenuexperiencehost.exe"}

def set_mode(m, _unused=None, remember=True):
    reset_word()
    cfg["mode"] = m
    if remember and cfg["remember_per_app"] and last_app:
        cfg["app_modes"][last_app] = m
        try: save()
        except OSError: pass
    refresh_icon()
    if cfg["show_indicator"]:
        overlay.show_badge(m)

def on_app_focus(exe):
    """Restore the mode last used in exe."""
    global last_app
    if not exe or exe == last_app or exe in SHELL or exe == os.path.basename(sys.executable).lower():
        return
    last_app = exe
    m = cfg["app_modes"].get(exe)
    if cfg["remember_per_app"] and m in enabled() and m != cfg["mode"]:
        set_mode(m, remember=False)

def focus_watcher():
    while True:
        time.sleep(0.3)
        try:
            if cfg["remember_per_app"]:
                on_app_focus(focus_info()[0])
        except Exception:
            pass

def hotkey_matches(spec, vk, want):
    mods, name = parse_hotkey(spec)
    return bool(name) and vk == key_vk(name) and all(want[m] for m in mods if m in want) and \
        all((not v) or (m in mods) for m, v in want.items())

def convert_clipboard():
    text = winclip.get_text()
    if not text:
        return notify("The clipboard has no text.")
    out = engine.convert_document(text, True, legacy_table)
    if winclip.set_text(out):
        notify("Clipboard converted to legacy font text.")

def convert_clipboard_back():
    text = winclip.get_text()
    if not text:
        return notify("The clipboard has no text.")
    if any("\u0d80" <= c <= "\u0dff" for c in text):
        return notify("The clipboard is already Unicode Sinhala.")
    if winclip.set_text(reverse.to_unicode(text)):
        notify("Clipboard converted to Unicode.")

def notify(message, title="Akuru"):
    if icon:
        try: icon.notify(message, title)
        except Exception: pass

CHECK_EVERY = 24 * 3600
new_release = None      # set when GitHub has a newer version
announced = ""
updating = threading.Lock()

def check_updates(manual=False):
    global new_release, announced
    try:
        release = updates.latest()
    except Exception:
        if manual: notify("Could not reach GitHub to check for updates.")
        return
    tag = release.get("tag_name", "")
    if not updates.is_newer(tag, VERSION):
        if manual: notify("You have the latest version (%s)." % VERSION)
        return
    new_release = release
    if icon:
        try: icon.update_menu()
        except Exception: pass
    if manual or tag != announced:      # the daily check mentions each version once
        announced = tag
        notify("Version %s is available. Choose 'Update now' in the tray menu." % tag.lstrip("v"))

def update_now(*_):
    """Download the installer, check it, start it and close Akuru so it can replace the files."""
    if not new_release or not updating.acquire(blocking=False):
        return
    try:
        asset = updates.installer_asset(new_release)
        if not asset or not updates.is_installed():
            webbrowser.open(updates.PAGE)       # portable copy, or nothing we can verify
            return
        notify("Downloading the update...")
        updates.run_installer(updates.download(asset))
    except Exception as ex:
        notify("The update failed: %s" % ex)
        webbrowser.open(updates.PAGE)
        return
    finally:
        updating.release()
    quit_app(icon)

def update_watcher():
    while True:
        time.sleep(CHECK_EVERY)
        try:
            if cfg["check_updates"]:
                check_updates()
        except Exception:
            pass

def cycle():
    on = enabled()
    if len(on) < 2:
        return
    nxt = on[(on.index(cfg["mode"]) + 1) % len(on)] if cfg["mode"] in on else on[0]
    set_mode(nxt)

def common(a, b):
    n = 0
    for x, y in zip(a, b):
        if x != y: break
        n += 1
    return n

candidates = []   # words offered in the panel right now
last_word = None  # (roman, text on screen, trailing space, form number, window) of the word just finished

def render(roman, form, mode):
    """form 0: as typed; 1: the other Sinhala output; 2: the plain English letters."""
    if form == 2:
        return roman
    u = to_uni(roman)
    legacy = (mode == "legacy") != (form == 1)
    return engine.to_legacy(u, legacy_table) if legacy else u

def drop_panel():
    global candidates
    if candidates or cfg["key_hints"] or cfg["meanings"]:
        overlay.show_panel("")
    candidates = []

def reset_word():
    """Forget everything about the text around the cursor (click, shortcut, window change)."""
    global buf, shown, last_word
    buf = shown = ""
    last_word = None
    drop_panel()

def update_panel():
    global candidates
    candidates = suggest.lookup(to_uni(buf)) if cfg["suggestions"] else []
    lines = ["%s  %s" % ("Tab" if i == 0 else "Ctrl+%d" % (i + 1), w) for i, w in enumerate(candidates)]
    hint = suggest.hints(buf) if cfg["key_hints"] and cfg["layout"] == "phonetic" else ""
    if cfg["meanings"]:
        for word in [to_uni(buf)] + candidates[:1]:     # the typed word, else the first suggestion
            found = meanings.lookup(word)
            if found:
                lines.append("%s = %s" % (word, ", ".join(found)))
                break
    if hint:
        lines.append(hint)
    if cfg["suggestions"] or cfg["key_hints"] or cfg["meanings"]:
        overlay.show_panel("\n".join(lines))

def accept(index):
    global buf, shown
    if index >= len(candidates):
        return
    word = candidates[index]
    new = engine.to_legacy(word, legacy_table) if eff == "legacy" else word
    c = common(shown, new)
    send(len(shown) - c, new[c:])
    suggest.learn(word)
    buf = shown = ""
    drop_panel()

def fix_word():
    """Cycle the last word: other Sinhala output -> English letters -> back."""
    global shown, last_word
    if buf:
        new_form = 1 if shown == render(buf, 0, eff) else 2 if shown == render(buf, 1, eff) else 0
        new = render(buf, new_form, eff)
        send(len(shown), new)
        shown = new
    elif last_word:
        roman, text, space, form, hwnd = last_word
        form = (form + 1) % 3
        new = render(roman, form, eff)
        send(len(text) + len(space), new + space)
        last_word = (roman, new, space, form, hwnd)

def after_modifiers(fn, *args):
    """Run fn once Ctrl/Alt/Shift are released, so the injected keys are not read as shortcuts."""
    def run():
        for _ in range(200):
            if not (down(0x10) or down(0x11) or down(0x12)):
                break
            time.sleep(0.01)
        fn(*args)
    threading.Thread(target=run, daemon=True).start()

def end_word(vk):
    """A key that is not a letter was pressed."""
    global buf, shown, last_word
    if buf:
        if cfg["suggestions"]:
            suggest.learn(to_uni(buf))
        last_word = (buf, shown, " ", 0, last_hwnd) if vk == 0x20 else None
    else:
        last_word = None
    buf = shown = ""
    drop_panel()

def mouse_hook(nCode, wParam, lParam):
    if nCode == 0 and wParam in (0x201, 0x204, 0x207):      # any button down
        try: reset_word()
        except Exception: pass
    return user32.CallNextHookEx(None, nCode, wParam, lParam)

_mouseproc = HOOKPROC(mouse_hook)

def layout_char(vk, scan, shift):
    """The character this key adds to the current word, or "" if it ends the word."""
    if cfg["layout"] == "wijesekara":
        ch = typed_char(vk, scan)
        return ch if ch and ch.isascii() and ch.isprintable() and ch != " " and not ch.isdigit() else ""
    if not 0x41 <= vk <= 0x5A:
        return ""
    caps = user32.GetKeyState(0x14) & 1
    return chr(vk) if bool(shift) != bool(caps) else chr(vk).lower()

def hook(nCode, wParam, lParam):
    global buf, shown, last_hwnd
    try:
        if nCode == 0 and wParam in (0x100, 0x104):
            k = KBD.from_address(lParam)
            if k.extra == MAGIC:  # injected by us
                return user32.CallNextHookEx(None, nCode, wParam, lParam)
            vk = k.vk
            ctrl, alt, shift = down(0x11), down(0x12), down(0x10)
            want = {"ctrl": bool(ctrl), "alt": bool(alt), "shift": bool(shift), "win": bool(down(0x5B) or down(0x5C))}
            if hotkey_matches(cfg["hotkey"], vk, want):
                threading.Thread(target=cycle, daemon=True).start()
                return 1
            if hotkey_matches(cfg["clip_hotkey"], vk, want):
                threading.Thread(target=convert_clipboard, daemon=True).start()
                return 1
            if hotkey_matches(cfg["clip_back_hotkey"], vk, want):
                threading.Thread(target=convert_clipboard_back, daemon=True).start()
                return 1
            if hotkey_matches(cfg["fix_hotkey"], vk, want):
                after_modifiers(fix_word)
                return 1
            global eff
            eff, fhw = effective_mode()
            if eff == "off" or vk in (0x10, 0xA0, 0xA1, 0x11, 0xA2, 0xA3, 0x12, 0xA4, 0xA5, 0x14):
                return user32.CallNextHookEx(None, nCode, wParam, lParam)
            hw = fhw or user32.GetForegroundWindow()
            if hw != last_hwnd:
                last_hwnd = hw
                reset_word()
            if candidates and ctrl and not alt and 0x31 <= vk <= 0x35 and vk - 0x31 < len(candidates):
                after_modifiers(accept, vk - 0x31)
                return 1
            if candidates and not (ctrl or alt or shift) and vk == 0x09:
                accept(0)
                return 1
            if candidates and vk == 0x1B:
                drop_panel()
                return 1
            if ctrl or alt or down(0x5B) or down(0x5C):
                reset_word()
            elif cfg["layout"] == "wijesekara" and eff == "legacy":
                return user32.CallNextHookEx(None, nCode, wParam, lParam)   # FM fonts already are this layout
            elif (ch := layout_char(vk, k.scan, shift)):
                buf += ch
                new = out_text(buf)
                c = common(shown, new)
                send(len(shown) - c, new[c:])
                shown = new
                if len(buf) == 1 and cfg["show_indicator"]:
                    overlay.show_badge(eff)
                update_panel()
                return 1
            else:
                end_word(vk)
                if eff == "legacy":
                    ch = typed_char(vk, k.scan)
                    if ch in PUNCT:
                        send(0, PUNCT[ch])
                        return 1
    except Exception:
        pass
    return user32.CallNextHookEx(None, nCode, wParam, lParam)

_hookproc = HOOKPROC(hook)

def hook_thread():
    h = user32.SetWindowsHookExW(13, _hookproc, kernel32.GetModuleHandleW(None), 0)
    if not h: open(os.path.join(os.environ.get('TEMP','.'), 'st_err.log'), 'w').write(str(ctypes.get_last_error()))
    user32.SetWindowsHookExW(14, _mouseproc, kernel32.GetModuleHandleW(None), 0)
    msg = wt.MSG()
    while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
        user32.TranslateMessage(ctypes.byref(msg)); user32.DispatchMessageW(ctypes.byref(msg))

# ---------------- tray ----------------
icon = None
def load_custom(kind):
    path = cfg.get("icons", {}).get(kind)
    if path and os.path.exists(path):
        try:
            return Image.open(path).convert("RGBA").resize((64, 64), Image.LANCZOS)
        except Exception:
            pass
    return None

def make_image(mode):
    return load_custom(mode) or icons.default_icon(mode)

def main_image():
    return load_custom("main") or icons.default_icon("main")

def refresh_icon():
    if icon:
        icon.icon = make_image(cfg["mode"])
        icon.title = "Akuru – " + tr(LABEL[cfg["mode"]])
        icon.update_menu()

dlg_open = False
def options_dialog(*_):
    global dlg_open
    if dlg_open: return
    dlg_open = True
    def run():
        global dlg_open
        r = tk.Tk(); r.title("Akuru – " + tr("Options...").rstrip(".")); r.resizable(False, False)
        theme.apply(r)
        try:
            r._ico = ImageTk.PhotoImage(main_image().resize((32, 32))); r.iconphoto(True, r._ico)
        except Exception:
            pass
        nb = ttk.Notebook(r); nb.pack(padx=10, pady=(10, 0))
        gen = ttk.Frame(nb, padding=14); nb.add(gen, text=tr("General"))
        mod = ttk.Frame(nb, padding=14); nb.add(mod, text=tr("Modes & Smart"))
        ico = ttk.Frame(nb, padding=14); nb.add(ico, text=tr("Icons"))
        hk = tk.StringVar(value=cfg["hotkey"]); sm = tk.StringVar(value=cfg["start_mode"])
        au = tk.BooleanVar(value=cfg["autostart"]); cb2 = tk.StringVar(value=cfg["clip_back_hotkey"]); fx = tk.StringVar(value=cfg["fix_hotkey"]); sg = tk.BooleanVar(value=cfg["suggestions"]); kh = tk.BooleanVar(value=cfg["key_hints"]); lf = tk.StringVar(value=cfg["legacy_font"])
        mv = {m: tk.BooleanVar(value=cfg["modes"].get(m, True)) for m in MODES}
        si = tk.BooleanVar(value=cfg["show_indicator"]); cu = tk.BooleanVar(value=cfg["check_updates"])
        rp = tk.BooleanVar(value=cfg["remember_per_app"]); sp = tk.BooleanVar(value=cfg["show_splash"]); mn = tk.BooleanVar(value=cfg["meanings"]); ck = tk.StringVar(value=cfg["clip_hotkey"])
        # ---- General
        ttk.Label(gen, text=tr("Switch-mode shortcut (cycles through the enabled modes):")).grid(row=0, column=0, columnspan=2, sticky="w")
        e = ttk.Entry(gen, textvariable=hk, width=28, state="readonly"); e.grid(row=1, column=0, sticky="w", pady=4)
        ttk.Label(gen, text=tr("click, then press the new combination"), foreground="gray").grid(row=1, column=1, padx=8)
        def cap(ev):
            ks = ev.keysym.lower()
            if ks in ("control_l", "control_r", "shift_l", "shift_r", "alt_l", "alt_r", "win_l", "win_r"): return "break"
            parts = []
            if ev.state & 0x4: parts.append("ctrl")
            if ev.state & 0x20000 or ev.state & 0x8: parts.append("alt")
            if ev.state & 0x1: parts.append("shift")
            if not parts: return "break"
            parts.append("space" if ks == "space" else ks)
            (ck if ev.widget is e2h else cb2 if ev.widget is e3h else fx if ev.widget is e4h else hk).set("+".join(parts)); return "break"
        e.bind("<KeyPress>", cap)
        ttk.Label(gen, text=tr("Startup mode:")).grid(row=2, column=0, sticky="w", pady=(10, 0))
        ttk.Combobox(gen, textvariable=sm, values=MODES, state="readonly", width=12).grid(row=2, column=1, sticky="w", pady=(10, 0))
        ttk.Label(gen, text=tr("Legacy font name (set this in your app):")).grid(row=3, column=0, sticky="w", pady=(10, 0))
        ttk.Entry(gen, textvariable=lf, width=16).grid(row=3, column=1, sticky="w", pady=(10, 0))
        ttk.Checkbutton(gen, text=tr("Start with Windows"), variable=au).grid(row=4, column=0, sticky="w", pady=(10, 0))
        ttk.Label(gen, text="Custom legacy map: %s" % LEGACY_FILE, foreground="gray").grid(row=5, column=0, columnspan=2, sticky="w", pady=(10, 0))
        ttk.Label(gen, text=tr("Convert clipboard to legacy (shortcut):")).grid(row=6, column=0, sticky="w", pady=(10, 0))
        e2h = ttk.Entry(gen, textvariable=ck, width=16, state="readonly"); e2h.grid(row=6, column=1, sticky="w", pady=(10, 0))
        e2h.bind("<KeyPress>", cap)
        ttk.Checkbutton(gen, text=tr("Show the mode badge next to the text cursor"), variable=si).grid(row=7, column=0, columnspan=2, sticky="w", pady=(10, 0))
        ttk.Checkbutton(gen, text=tr("Remember the mode for each program"), variable=rp).grid(row=8, column=0, columnspan=2, sticky="w")
        ttk.Checkbutton(gen, text=tr("Check for updates automatically (at start and daily)"), variable=cu).grid(row=9, column=0, columnspan=2, sticky="w")
        ttk.Label(gen, text=tr("Convert clipboard back to Unicode:")).grid(row=10, column=0, sticky="w", pady=(10, 0))
        e3h = ttk.Entry(gen, textvariable=cb2, width=16, state="readonly"); e3h.grid(row=10, column=1, sticky="w", pady=(10, 0))
        e3h.bind("<KeyPress>", cap)
        ttk.Label(gen, text=tr("Fix the last word (shortcut):")).grid(row=11, column=0, sticky="w", pady=(10, 0))
        e4h = ttk.Entry(gen, textvariable=fx, width=16, state="readonly"); e4h.grid(row=11, column=1, sticky="w", pady=(10, 0))
        e4h.bind("<KeyPress>", cap)
        ttk.Checkbutton(gen, text=tr("Suggest words while typing (learns your words, stored only on this PC)"), variable=sg).grid(row=12, column=0, columnspan=2, sticky="w", pady=(10, 0))
        ttk.Checkbutton(gen, text=tr("Show key hints for beginners"), variable=kh).grid(row=13, column=0, columnspan=2, sticky="w")
        ttk.Button(gen, text=tr("Forget learned words"), command=suggest.forget).grid(row=14, column=0, sticky="w", pady=(4, 0))
        ly = tk.StringVar(value=cfg["layout"]); th = tk.StringVar(value=cfg["theme"]); la = tk.StringVar(value=cfg["language"])
        for row, (label, var, values) in enumerate((("Keyboard layout:", ly, ("phonetic", "wijesekara")),
                                                    ("Appearance:", th, ("system", "light", "dark")),
                                                    ("Language:", la, ("en", "si"))), 15):
            ttk.Label(gen, text=tr(label)).grid(row=row, column=0, sticky="w", pady=(6, 0))
            ttk.Combobox(gen, textvariable=var, values=values, state="readonly", width=12).grid(row=row, column=1, sticky="w", pady=(6, 0))
        ttk.Checkbutton(gen, text=tr("Show the splash screen at startup"), variable=sp).grid(row=18, column=0, columnspan=2, sticky="w", pady=(6, 0))
        ttk.Checkbutton(gen, text=tr("Show meanings of words"), variable=mn).grid(row=19, column=0, columnspan=2, sticky="w")
        bar0 = ttk.Frame(gen); bar0.grid(row=20, column=0, columnspan=2, sticky="w", pady=(14, 0))
        ttk.Button(bar0, text=tr("Help (key map)"), command=show_help).pack(side="left")
        ttk.Button(bar0, text="About / License", command=show_about).pack(side="left", padx=8)
        # ---- Modes & Smart
        mf = ttk.LabelFrame(mod, text="Modes in the switch cycle / tray menu"); mf.pack(fill="x")
        for m in MODES:
            ttk.Checkbutton(mf, text=tr(LABEL[m]), variable=mv[m]).pack(anchor="w", padx=8)
        sf = ttk.LabelFrame(mod, text="Smart mode: what to type on the page of each program")
        sf.pack(fill="x", pady=(10, 0))
        grid = ttk.Frame(sf); grid.pack(padx=6, pady=4)
        for c, t in enumerate(("Program (exe)", "Typing mode", "Page window classes (optional)")):
            ttk.Label(grid, text=t, foreground="gray").grid(row=0, column=c, sticky="w", padx=3)
        rows = []
        def add_row(exe="", mode="unicode", classes=""):
            n = max([w[0].grid_info()["row"] for _a, _b, _c, w in rows], default=0) + 1
            ev, mvv, cv = tk.StringVar(value=exe), tk.StringVar(value=mode), tk.StringVar(value=classes)
            e1 = ttk.Entry(grid, textvariable=ev, width=16); e1.grid(row=n, column=0, padx=3, pady=1)
            c1 = ttk.Combobox(grid, textvariable=mvv, values=("unicode", "legacy"), state="readonly", width=9); c1.grid(row=n, column=1, padx=3)
            e2 = ttk.Entry(grid, textvariable=cv, width=22); e2.grid(row=n, column=2, padx=3)
            item = (ev, mvv, cv, (e1, c1, e2))
            def remove():
                for w in item[3] + (x,): w.destroy()
                rows.remove(item)
            x = ttk.Button(grid, text="Remove", width=8, command=remove); x.grid(row=n, column=3, padx=3)
            rows.append(item)
        for e_, ru in cfg["smart_rules"].items():
            add_row(e_, ru.get("mode", "unicode"), ",".join(ru.get("classes", [])))
        info = tk.StringVar(value="Programs not listed stay in English. Use Remove to delete a rule.")
        ttk.Label(sf, textvariable=info, foreground="gray").pack(anchor="w", padx=6)
        bar = ttk.Frame(sf); bar.pack(anchor="w", padx=6, pady=4)
        ttk.Button(bar, text="Add program", command=lambda: add_row()).pack(side="left")
        def ident():
            info.set("Click into the page/control you want to detect, you have 4 seconds...")
            def later():
                exe, cls, _ = focus_info()
                if exe:
                    add_row(exe, "unicode", cls)
                info.set("Added: %s  (window class %s)" % (exe or "?", cls or "?"))
            r.after(4000, later)
        ttk.Button(bar, text="Detect focused program (4 s)", command=ident).pack(side="left", padx=6)
        # ---- Icons
        ttk.Label(ico, text="Pick your own image (PNG / ICO / JPG) for the app and for each mode.\nThe tray icon changes with the mode; the main icon is used on dialog windows.",
                  foreground="gray").grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))
        ipaths = {}; previews = {}
        names = {"main": "Main icon", **{m: LABEL[m].split(" (")[0] for m in MODES}}
        def preview(kind):
            custom = None
            p = ipaths[kind].get()
            if p and os.path.exists(p):
                try: custom = Image.open(p).convert("RGBA").resize((32, 32), Image.LANCZOS)
                except Exception: pass
            img = custom or icons.default_icon(kind, 32)
            previews[kind] = ImageTk.PhotoImage(img)
            plabels[kind].configure(image=previews[kind])
        plabels = {}
        for n, kind in enumerate(["main"] + MODES):
            ipaths[kind] = tk.StringVar(value=cfg.get("icons", {}).get(kind, ""))
            ttk.Label(ico, text=names[kind], width=18).grid(row=n + 1, column=0, sticky="w", pady=3)
            plabels[kind] = tk.Label(ico); plabels[kind].grid(row=n + 1, column=1, padx=6)
            ttk.Entry(ico, textvariable=ipaths[kind], width=34, state="readonly").grid(row=n + 1, column=2, padx=4)
            def browse(k=kind):
                p = filedialog.askopenfilename(parent=r, title="Choose icon", filetypes=[("Images", "*.png *.ico *.jpg *.jpeg *.bmp")])
                if p: ipaths[k].set(p); preview(k)
            def reset(k=kind):
                ipaths[k].set(""); preview(k)
            bt = ttk.Frame(ico); bt.grid(row=n + 1, column=3)
            ttk.Button(bt, text="Browse...", command=browse).pack(side="left")
            ttk.Button(bt, text="Reset", command=reset).pack(side="left", padx=4)
            preview(kind)
        # ---- buttons
        def ok():
            if sum(v.get() for v in mv.values()) < 2:
                messagebox.showwarning("Akuru", "Keep at least two modes enabled so you can switch.", parent=r); return
            rules = {}
            for ev, mvv, cv, _w in rows:
                exe = ev.get().strip().lower()
                if exe:
                    rules[exe] = {"mode": mvv.get(), "classes": [c.strip() for c in cv.get().split(",") if c.strip()]}
            cfg["smart_rules"] = rules
            cfg["modes"] = {m: v.get() for m, v in mv.items()}
            cfg["icons"] = {k: v.get() for k, v in ipaths.items() if v.get()}
            if cfg["mode"] not in enabled(): set_mode(enabled()[0])
            if sm.get() not in enabled(): sm.set(enabled()[0])
            cfg.update(hotkey=hk.get(), start_mode=sm.get(), autostart=au.get(), legacy_font=lf.get(),
                       show_indicator=si.get(), check_updates=cu.get(), remember_per_app=rp.get(), clip_hotkey=ck.get(), clip_back_hotkey=cb2.get(), fix_hotkey=fx.get(), show_splash=sp.get(), layout=ly.get(), theme=th.get(), language=la.get(), suggestions=sg.get(), key_hints=kh.get())
            theme.mode, i18n.lang = cfg["theme"], cfg["language"]
            reset_word(); save(); set_autostart(cfg["autostart"]); refresh_icon(); r.destroy()
            if mn.get() != cfg["meanings"]:
                set_meanings(mn.get())
        b = ttk.Frame(r); b.pack(pady=10, anchor="e", padx=12)
        ttk.Button(b, text=tr("Save"), command=ok).pack(side="left", padx=4)
        ttk.Button(b, text=tr("Cancel"), command=r.destroy).pack(side="left")
        r.mainloop(); dlg_open = False
    threading.Thread(target=run, daemon=True).start()

def set_autostart(on):
    import winreg
    k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE)
    if on:
        exe = sys.executable if getattr(sys, "frozen", False) else '"%s" "%s"' % (sys.executable, os.path.abspath(__file__))
        winreg.SetValueEx(k, APP, 0, winreg.REG_SZ, exe if getattr(sys, "frozen", False) else exe)
    else:
        try: winreg.DeleteValue(k, APP)
        except FileNotFoundError: pass

def show_help(*_):
    helpdlg.open_help(cfg["hotkey"], main_image)

def show_converter(*_):
    convdlg.open_converter(main_image, lambda: legacy_table, lambda: cfg.get("legacy_font", "FM Abhaya"))

def show_about(*_):
    helpdlg.open_about(VERSION, main_image)

def show_tutorial(*_):
    tutorial.open_tutorial(cfg["hotkey"], cfg["language"], main_image)

def quit_app(ic, *_):
    suggest.save(); ic.stop(); os._exit(0)

def ask(message):
    # yes/no, on top of other windows
    return ctypes.windll.user32.MessageBoxW(None, message, "Akuru", 0x4 | 0x20 | 0x40000 | 0x10000) == 6

fetching = threading.Lock()

def get_dictionary():
    """Make sure the meanings data is here, asking before the first download."""
    if meanings.available():
        meanings.load()
        return True
    if not fetching.acquire(blocking=False):
        return False
    try:
        if not ask("Meanings need a dictionary of about %d MB from github.com/ipmanlk/OSDB.\n"
                   "It is downloaded once and then works offline.\n\nDownload it now?" % meanings.SIZE_MB):
            return False
        notify("Downloading the dictionary...")
        meanings.download()
        meanings.load()
        notify("The dictionary is ready.")
        return True
    except Exception as ex:
        notify("The dictionary download failed: %s" % ex)
        return False
    finally:
        fetching.release()

def set_meanings(on):
    def run():
        cfg["meanings"] = bool(on) and get_dictionary()
        drop_panel()
        overlay.show_panel("")
        save()
        if icon:
            icon.update_menu()
    threading.Thread(target=run, daemon=True).start()

def show_dictionary(*_):
    def run():
        if get_dictionary():
            dictdlg.open_dictionary(main_image, to_uni)
    threading.Thread(target=run, daemon=True).start()

def toggle(key):
    cfg[key] = not cfg[key]
    drop_panel()
    overlay.show_panel("")
    save()

def mk(m):
    return pystray.MenuItem(lambda _: tr(LABEL[m]), lambda *_: set_mode(m, False), checked=lambda _: cfg["mode"] == m, radio=True,
                            visible=lambda _: m in enabled())

def main():
    global icon
    mutex = kernel32.CreateMutexW(None, False, "AkuruSingleton")
    if ctypes.get_last_error() == 183: return
    if cfg["show_splash"]:
        overlay.show_splash(main_image(), VERSION)
    threading.Thread(target=hook_thread, daemon=True).start()
    threading.Thread(target=focus_watcher, daemon=True).start()
    threading.Thread(target=update_watcher, daemon=True).start()
    menu = pystray.Menu(mk("unicode"), mk("legacy"), mk("smart"), mk("off"), pystray.Menu.SEPARATOR,
                        pystray.MenuItem(lambda _: tr("Word suggestions"), lambda *_: toggle("suggestions"), checked=lambda _: cfg["suggestions"]),
                        pystray.MenuItem(lambda _: tr("Show meanings"), lambda *_: set_meanings(not cfg["meanings"]), checked=lambda _: cfg["meanings"]),
                        pystray.MenuItem(lambda _: tr("Dictionary..."), show_dictionary),
                        pystray.MenuItem(lambda _: tr("Key hints"), lambda *_: toggle("key_hints"), checked=lambda _: cfg["key_hints"]),
                        pystray.MenuItem(lambda _: tr("Options..."), options_dialog),
                        pystray.MenuItem(lambda _: tr("Converter (Unicode / Legacy)..."), show_converter),
                        pystray.MenuItem(lambda _: tr("Help (key map)"), show_help),
                        pystray.MenuItem(lambda _: tr("Tutorial"), show_tutorial),
                        pystray.MenuItem(lambda _: tr("Check for updates"), lambda *_: threading.Thread(
                            target=check_updates, args=(True,), daemon=True).start()),
                        pystray.MenuItem(lambda _: "%s (%s)" % (tr("Update now"), (new_release or {}).get("tag_name", "").lstrip("v")),
                                         lambda *_: threading.Thread(target=update_now, daemon=True).start(),
                                         visible=lambda _: new_release is not None),
                        pystray.MenuItem(lambda _: tr("About"), show_about),
                        pystray.MenuItem(lambda _: tr("Exit"), quit_app))
    icon = pystray.Icon(APP, make_image(cfg["mode"]), "Akuru – " + tr(LABEL[cfg["mode"]]), menu)
    def ready(ic):
        ic.visible = True
        if not cfg["tutorial_seen"]:
            cfg["tutorial_seen"] = True
            try: save()
            except OSError: pass
            show_tutorial()
        if cfg["check_updates"]:
            check_updates()
    icon.run(setup=ready)

if __name__ == "__main__":
    main()



