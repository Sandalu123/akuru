"""The single UI thread. Every Tk window (dialogs and pop-ups) is created here: Tk objects must not be shared
between threads, and variables and images attach to the first Tk root. Other threads talk to it with post()."""
import ctypes, ctypes.wintypes as wt, queue, threading, time, traceback

log_path = None     # set by the app; errors on the UI thread are written here

def log_error(*_):
    if log_path:
        try:
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(time.strftime("%Y-%m-%d %H:%M:%S\n") + traceback.format_exc() + "\n")
        except OSError:
            pass

user32 = ctypes.WinDLL("user32")
user32.GetForegroundWindow.restype = wt.HWND
user32.GetParent.restype = wt.HWND
user32.GetParent.argtypes = [wt.HWND]
user32.SetForegroundWindow.argtypes = [wt.HWND]
user32.SetWindowPos.argtypes = [wt.HWND, wt.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wt.UINT]
user32.ClientToScreen.argtypes = [wt.HWND, ctypes.POINTER(wt.POINT)]
user32.GetWindowRect.argtypes = [wt.HWND, ctypes.POINTER(wt.RECT)]
user32.GetWindowLongW.argtypes = [wt.HWND, ctypes.c_int]
user32.SetWindowLongW.argtypes = [wt.HWND, ctypes.c_int, wt.LONG]

class GTI(ctypes.Structure):
    _fields_ = [("cbSize", wt.DWORD), ("flags", wt.DWORD), ("hwndActive", wt.HWND), ("hwndFocus", wt.HWND),
                ("hwndCapture", wt.HWND), ("hwndMenuOwner", wt.HWND), ("hwndMoveSize", wt.HWND),
                ("hwndCaret", wt.HWND), ("rcCaret", wt.RECT)]

class MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wt.DWORD), ("rcMonitor", wt.RECT), ("rcWork", wt.RECT), ("dwFlags", wt.DWORD)]

user32.MonitorFromPoint.restype = wt.HMONITOR
user32.MonitorFromPoint.argtypes = [wt.POINT, wt.DWORD]
user32.GetMonitorInfoW.argtypes = [wt.HMONITOR, ctypes.POINTER(MONITORINFO)]

def on_screen(x, y, width, height):
    """Move a window of this size so that all of it is inside the screen nearest to (x, y)."""
    info = MONITORINFO(); info.cbSize = ctypes.sizeof(info)
    if not user32.GetMonitorInfoW(user32.MonitorFromPoint(wt.POINT(x, y), 2), ctypes.byref(info)):
        return x, y
    area = info.rcWork
    return (max(area.left, min(x, area.right - width)), max(area.top, min(y, area.bottom - height)))

def caret_pos():
    """Screen (x, y) just below the text caret; falls back to the lower right of the active window
    (many modern apps draw their own caret and do not report it)."""
    fg = user32.GetForegroundWindow()
    g = GTI(); g.cbSize = ctypes.sizeof(GTI)
    tid = user32.GetWindowThreadProcessId(fg, None) if fg else 0
    if tid and user32.GetGUIThreadInfo(tid, ctypes.byref(g)) and g.hwndCaret:
        p = wt.POINT(g.rcCaret.left, g.rcCaret.bottom)
        user32.ClientToScreen(g.hwndCaret, ctypes.byref(p))
        return p.x + 2, p.y + 4
    r = wt.RECT()
    if fg and user32.GetWindowRect(fg, ctypes.byref(r)):
        return r.right - 90, r.bottom - 70
    return 100, 100

_q = queue.Queue()
_started = False
_lock = threading.Lock()

def post(fn):
    """Run fn(root) on the overlay thread."""
    global _started
    with _lock:
        if not _started:
            _started = True
            threading.Thread(target=_run, daemon=True).start()
    _q.put(fn)

def _run():
    import tkinter as tk
    root = tk.Tk(); root.withdraw()
    root.report_callback_exception = log_error
    def pump():
        try:
            while True:
                try: _q.get_nowait()(root)
                except queue.Empty: raise
                except Exception: log_error()
        except queue.Empty:
            pass
        root.after(30, pump)
    pump()
    root.mainloop()

# TOOLWINDOW (no taskbar button) | NOACTIVATE (never takes focus) | TRANSPARENT (ignores the mouse) | LAYERED
EX_POPUP = 0x80 | 0x08000000 | 0x20 | 0x80000
HIDDEN_AT = "+-32000+-32000"

class Popup:
    """A borderless window that is shown without activating it and ignores the mouse.

    Tk rewrites the window styles when it first maps a window, and that first map activates it. So each pop-up is
    mapped once, off screen, then styled, and from then on only moved: it is never withdrawn and mapped again."""
    def __init__(self, root):
        import tkinter as tk
        self.win = tk.Toplevel(root)
        self.win.withdraw()
        self.win.overrideredirect(True)
        self.win.attributes("-toolwindow", True)     # set through Tk so the first map has no taskbar button
        self.win.attributes("-topmost", True)
        self.win.attributes("-alpha", 0.0)
        self.win.geometry(HIDDEN_AT)
        before = user32.GetForegroundWindow()
        self.win.deiconify()
        self.win.update_idletasks()
        self.hwnd = int(self.win.wm_frame(), 16)
        user32.SetWindowLongW(self.hwnd, -20, user32.GetWindowLongW(self.hwnd, -20) | EX_POPUP)
        if before and user32.GetForegroundWindow() == self.hwnd:
            user32.SetForegroundWindow(before)       # give the keyboard straight back
        self.win.attributes("-alpha", 0.94)
        self._timer = None

    def show(self, x, y, ms=None):
        self.win.update_idletasks()                  # so the size matches the new text
        self.win.geometry("+%d+%d" % on_screen(x, y, self.win.winfo_reqwidth(), self.win.winfo_reqheight()))
        # above other windows, without activating: NOSIZE | NOMOVE | NOACTIVATE
        user32.SetWindowPos(self.hwnd, -1, 0, 0, 0, 0, 0x1 | 0x2 | 0x10)
        if self._timer:
            self.win.after_cancel(self._timer); self._timer = None
        if ms:
            self._timer = self.win.after(ms, self.hide)

    def hide(self):
        self.win.geometry(HIDDEN_AT)

BADGE = {"unicode": ("U", "#1e5ac8"), "legacy": ("L", "#1e8c46"), "smart": ("S", "#823caa"), "off": ("EN", "#6e6e6e")}
_badge = None
_panel = None

def _make_badge(root):
    global _badge
    import tkinter as tk
    if _badge is None:
        _badge = Popup(root)
        _badge.label = tk.Label(_badge.win, font=("Segoe UI", 9, "bold"), fg="white", padx=6, pady=1)
        _badge.label.pack()
    return _badge

def _make_panel(root):
    global _panel
    import tkinter as tk
    if _panel is None:
        _panel = Popup(root)
        _panel.label = tk.Label(_panel.win, font=("Nirmala UI", 11), justify="left", bg="#fffbe6",
                                fg="#222", padx=8, pady=4, relief="solid", bd=1)
        _panel.label.pack()
    return _panel

def prepare():
    """Create the pop-ups at startup, so no window is ever created while you are typing."""
    post(_make_badge)
    post(_make_panel)

def show_badge(mode):
    """Flash the mode letter next to the caret."""
    pos = caret_pos()
    def do(root):
        badge = _make_badge(root)
        text, color = BADGE[mode]
        badge.label.config(text=text, bg=color)
        badge.show(pos[0], pos[1], 1200)
    post(do)

def show_panel(text):
    """Suggestions, meanings and key hints below the caret. Empty text hides it."""
    pos = caret_pos() if text else None
    def do(root):
        panel = _make_panel(root)
        if not text:
            panel.hide()
            return
        panel.label.config(text=text)
        panel.show(pos[0], pos[1] + 18, 6000)
    post(do)

def show_splash(logo, version, ms=1800):
    """Centred logo and name while Akuru starts. It never takes focus."""
    def do(root):
        import tkinter as tk
        from PIL import ImageTk
        p = Popup(root)
        box = tk.Frame(p.win, bg="#2b1b4d", padx=56, pady=28); box.pack()
        p.win.image = ImageTk.PhotoImage(logo.resize((112, 112)), master=root)   # kept alive by the window
        tk.Label(box, image=p.win.image, bg="#2b1b4d").pack()
        tk.Label(box, text="Akuru", font=("Segoe UI", 22, "bold"), fg="white", bg="#2b1b4d").pack(pady=(10, 0))
        tk.Label(box, text="Version %s" % version, font=("Segoe UI", 9), fg="#cbbcf0", bg="#2b1b4d").pack()
        p.win.update_idletasks()
        p.show((root.winfo_screenwidth() - p.win.winfo_reqwidth()) // 2,
               (root.winfo_screenheight() - p.win.winfo_reqheight()) // 2)
        root.after(ms, p.win.destroy)
    post(do)
