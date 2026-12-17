import ctypes, json, os, sys, threading, ctypes.wintypes as wt
import tkinter as tk
from tkinter import ttk, messagebox
import pystray
from PIL import Image, ImageDraw, ImageFont
import engine

APP = "SinhalaTyper"
CFG_DIR = os.path.join(os.environ.get("APPDATA", "."), APP)
CFG = os.path.join(CFG_DIR, "settings.json")
LEGACY_FILE = os.path.join(CFG_DIR, "legacy_map.json")
DEFAULTS = {"mode": "unicode", "hotkey": "ctrl+alt+space", "start_mode": "unicode",
            "autostart": False, "notify": True, "legacy_font": "FM Abhaya",
            "modes": {"unicode": True, "legacy": True, "smart": True, "off": True},
            # exe -> which Sinhala mode to use on the page, and the focused-window classes that count as "the page"
            # (empty list = anything that is not a plain input box)
            "smart_rules": {"winword.exe": {"mode": "unicode", "classes": ["_WwG"]},
                            "coreldrw.exe": {"mode": "legacy", "classes": []}}}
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

def _cp(c): return bytes([c]).decode("cp1252")
# In FM fonts the ASCII punctuation keys show Sinhala letters; map to the glyph codes that draw real punctuation.
PUNCT = {",": _cp(0x22), ".": _cp(0x27), ":": _cp(0x28), ";": _cp(0xA6), "(": _cp(0x5E), ")": _cp(0x26),
         "?": _cp(0x40), "!": _cp(0xE6), "'": "z", "/": _cp(0x24), "%": _cp(0x5D), "*": _cp(0x29),
         "=": _cp(0x7D), "{": _cp(0x99), "}": _cp(0x9A), "+": _cp(0xAC), '"': "\u2014"}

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
def out_text(roman):
    u = engine.transliterate(roman)
    return engine.to_legacy(u, legacy_table) if eff == "legacy" else u

def set_mode(m, notify=True):
    global buf, shown
    buf = shown = ""
    cfg["mode"] = m
    refresh_icon()
    if notify and cfg["notify"] and icon:
        try: icon.notify(LABEL[m], "Sinhala Typer")
        except Exception: pass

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

def hook(nCode, wParam, lParam):
    global buf, shown, last_hwnd
    try:
        if nCode == 0 and wParam in (0x100, 0x104):
            k = KBD.from_address(lParam)
            if k.extra == MAGIC:  # injected by us
                return user32.CallNextHookEx(None, nCode, wParam, lParam)
            vk = k.vk
            ctrl, alt, shift = down(0x11), down(0x12), down(0x10)
            mods, name = parse_hotkey(cfg["hotkey"])
            want = {"ctrl": bool(ctrl), "alt": bool(alt), "shift": bool(shift), "win": bool(down(0x5B) or down(0x5C))}
            if vk == key_vk(name) and all(want[m] for m in mods if m in want) and \
                    all((not v) or (m in mods) for m, v in want.items()):
                threading.Thread(target=cycle, daemon=True).start()
                return 1
            global eff
            eff, fhw = effective_mode()
            if eff == "off" or vk in (0x10, 0xA0, 0xA1, 0x11, 0xA2, 0xA3, 0x12, 0xA4, 0xA5, 0x14):
                return user32.CallNextHookEx(None, nCode, wParam, lParam)
            hw = fhw or user32.GetForegroundWindow()
            if hw != last_hwnd:
                last_hwnd = hw; buf = shown = ""
            if ctrl or alt or down(0x5B) or down(0x5C):
                buf = shown = ""
            elif 0x41 <= vk <= 0x5A:
                caps = user32.GetKeyState(0x14) & 1
                ch = chr(vk)
                ch = ch if (bool(shift) != bool(caps)) else ch.lower()
                buf += ch
                new = out_text(buf)
                c = common(shown, new)
                send(len(shown) - c, new[c:])
                shown = new
                return 1
            else:
                buf = shown = ""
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
    msg = wt.MSG()
    while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
        user32.TranslateMessage(ctypes.byref(msg)); user32.DispatchMessageW(ctypes.byref(msg))

# ---------------- tray ----------------
icon = None
def make_image(mode):
    col = {"unicode": (30, 90, 200), "legacy": (30, 140, 70), "smart": (130, 60, 170), "off": (110, 110, 110)}[mode]
    txt = {"unicode": "සි", "legacy": "ල", "smart": "ස්", "off": "EN"}[mode]
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 2, 62, 62), 12, fill=col)
    try:
        f = ImageFont.truetype("Nirmala.ttc", 34 if mode != "off" else 28)
    except Exception:
        f = ImageFont.load_default()
    d.text((32, 32), txt, font=f, fill="white", anchor="mm")
    return im

def refresh_icon():
    if icon:
        icon.icon = make_image(cfg["mode"])
        icon.title = "Sinhala Typer – " + LABEL[cfg["mode"]]
        icon.update_menu()

dlg_open = False
def options_dialog(*_):
    global dlg_open
    if dlg_open: return
    dlg_open = True
    def run():
        global dlg_open
        r = tk.Tk(); r.title("Sinhala Typer – Options"); r.resizable(False, False)
        f = ttk.Frame(r, padding=14); f.pack()
        hk = tk.StringVar(value=cfg["hotkey"]); sm = tk.StringVar(value=cfg["start_mode"])
        au = tk.BooleanVar(value=cfg["autostart"]); nt = tk.BooleanVar(value=cfg["notify"])
        lf = tk.StringVar(value=cfg["legacy_font"])
        mv = {m: tk.BooleanVar(value=cfg["modes"].get(m, True)) for m in MODES}
        ttk.Label(f, text="Switch-mode shortcut (cycles through the enabled modes):").grid(row=0, column=0, columnspan=2, sticky="w")
        e = ttk.Entry(f, textvariable=hk, width=28, state="readonly"); e.grid(row=1, column=0, sticky="w", pady=4)
        ttk.Label(f, text="click, then press the new combination", foreground="gray").grid(row=1, column=1, padx=8)
        def cap(ev):
            ks = ev.keysym.lower()
            if ks in ("control_l", "control_r", "shift_l", "shift_r", "alt_l", "alt_r", "win_l", "win_r"): return "break"
            parts = []
            if ev.state & 0x4: parts.append("ctrl")
            if ev.state & 0x20000 or ev.state & 0x8: parts.append("alt")
            if ev.state & 0x1: parts.append("shift")
            if not parts: return "break"
            parts.append("space" if ks == "space" else ks)
            hk.set("+".join(parts)); return "break"
        e.bind("<KeyPress>", cap)
        ttk.Label(f, text="Startup mode:").grid(row=2, column=0, sticky="w", pady=(8, 0))
        ttk.Combobox(f, textvariable=sm, values=MODES, state="readonly", width=12).grid(row=2, column=1, sticky="w", pady=(8, 0))
        ttk.Label(f, text="Legacy font name (set this in your app):").grid(row=3, column=0, sticky="w", pady=(8, 0))
        ttk.Entry(f, textvariable=lf, width=16).grid(row=3, column=1, sticky="w", pady=(8, 0))
        ttk.Checkbutton(f, text="Start with Windows", variable=au).grid(row=4, column=0, sticky="w", pady=(8, 0))
        ttk.Checkbutton(f, text="Show notification when mode changes", variable=nt).grid(row=5, column=0, sticky="w")
        ttk.Label(f, text="Custom legacy map: %s" % LEGACY_FILE, foreground="gray").grid(row=6, column=0, columnspan=2, sticky="w", pady=(8, 0))
        def ok():
            if sum(v.get() for v in mv.values()) < 2:
                messagebox.showwarning("Sinhala Typer", "Keep at least two modes enabled so you can switch.", parent=r); return
            rules = {}
            for ev, mvv, cv, _w in rows:
                exe = ev.get().strip().lower()
                if exe:
                    rules[exe] = {"mode": mvv.get(), "classes": [c.strip() for c in cv.get().split(",") if c.strip()]}
            cfg["smart_rules"] = rules
            cfg["modes"] = {m: v.get() for m, v in mv.items()}
            if cfg["mode"] not in enabled(): set_mode(enabled()[0], False)
            if sm.get() not in enabled(): sm.set(enabled()[0])
            cfg.update(hotkey=hk.get(), start_mode=sm.get(), autostart=au.get(), notify=nt.get(), legacy_font=lf.get())
            save(); set_autostart(cfg["autostart"]); r.destroy()
        mf = ttk.LabelFrame(f, text="Modes in the switch cycle / tray menu"); mf.grid(row=7, column=0, columnspan=2, sticky="we", pady=(10, 0))
        for m in MODES:
            ttk.Checkbutton(mf, text=LABEL[m], variable=mv[m]).pack(anchor="w", padx=8)
        sf = ttk.LabelFrame(f, text="Smart mode: what to type on the page of each program")
        sf.grid(row=8, column=0, columnspan=2, sticky="we", pady=(10, 0))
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
        for e, ru in cfg["smart_rules"].items():
            add_row(e, ru.get("mode", "unicode"), ",".join(ru.get("classes", [])))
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
        b = ttk.Frame(f); b.grid(row=9, column=0, columnspan=2, pady=(12, 0), sticky="e")
        ttk.Button(b, text="Save", command=ok).pack(side="left", padx=4)
        ttk.Button(b, text="Cancel", command=r.destroy).pack(side="left")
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

def quit_app(ic, *_):
    ic.stop(); os._exit(0)

def mk(m):
    return pystray.MenuItem(LABEL[m], lambda *_: set_mode(m, False), checked=lambda _: cfg["mode"] == m, radio=True,
                            visible=lambda _: m in enabled())

def main():
    global icon
    mutex = kernel32.CreateMutexW(None, False, "SinhalaTyperSingleton")
    if ctypes.get_last_error() == 183: return
    threading.Thread(target=hook_thread, daemon=True).start()
    menu = pystray.Menu(mk("unicode"), mk("legacy"), mk("smart"), mk("off"), pystray.Menu.SEPARATOR,
                        pystray.MenuItem("Options...", options_dialog),
                        pystray.MenuItem("Exit", quit_app))
    icon = pystray.Icon(APP, make_image(cfg["mode"]), "Sinhala Typer – " + LABEL[cfg["mode"]], menu)
    icon.run()

if __name__ == "__main__":
    main()



