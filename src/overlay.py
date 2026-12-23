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
user32.ClientToScreen.argtypes = [wt.HWND, ctypes.POINTER(wt.POINT)]
user32.GetWindowRect.argtypes = [wt.HWND, ctypes.POINTER(wt.RECT)]
user32.GetWindowLongW.argtypes = [wt.HWND, ctypes.c_int]
user32.SetWindowLongW.argtypes = [wt.HWND, ctypes.c_int, wt.LONG]

class GTI(ctypes.Structure):
    _fields_ = [("cbSize", wt.DWORD), ("flags", wt.DWORD), ("hwndActive", wt.HWND), ("hwndFocus", wt.HWND),
                ("hwndCapture", wt.HWND), ("hwndMenuOwner", wt.HWND), ("hwndMoveSize", wt.HWND),
                ("hwndCaret", wt.HWND), ("rcCaret", wt.RECT)]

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

class Popup:
    """A borderless window that is shown without activating it and ignores the mouse."""
    def __init__(self, root):
        import tkinter as tk
        self.win = tk.Toplevel(root)
        self.win.withdraw()
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self.win.update_idletasks()
        hwnd = user32.GetParent(self.win.winfo_id()) or self.win.winfo_id()
        ex = user32.GetWindowLongW(hwnd, -20)
        # NOACTIVATE | TOOLWINDOW | TRANSPARENT | LAYERED
        user32.SetWindowLongW(hwnd, -20, ex | 0x08000000 | 0x80 | 0x20 | 0x80000)
        self.win.attributes("-alpha", 0.94)
        self._timer = None

    def show(self, x, y, ms=None):
        self.win.geometry("+%d+%d" % (x, y))
        self.win.deiconify()
        if self._timer:
            self.win.after_cancel(self._timer); self._timer = None
        if ms:
            self._timer = self.win.after(ms, self.hide)

    def hide(self):
        self.win.withdraw()

BADGE = {"unicode": ("U", "#1e5ac8"), "legacy": ("L", "#1e8c46"), "smart": ("S", "#823caa"), "off": ("EN", "#6e6e6e")}
_badge = None

def show_badge(mode):
    """Flash the mode letter next to the caret."""
    pos = caret_pos()
    def do(root):
        global _badge
        import tkinter as tk
        if _badge is None:
            _badge = Popup(root)
            _badge.label = tk.Label(_badge.win, font=("Segoe UI", 9, "bold"), fg="white", padx=6, pady=1)
            _badge.label.pack()
        text, color = BADGE[mode]
        _badge.label.config(text=text, bg=color)
        _badge.show(pos[0], pos[1], 1200)
    post(do)

_panel = None

def show_panel(text):
    """Suggestions / key hints below the caret. Empty text hides it."""
    pos = caret_pos() if text else None
    def do(root):
        global _panel
        import tkinter as tk
        if _panel is None:
            _panel = Popup(root)
            _panel.label = tk.Label(_panel.win, font=("Nirmala UI", 11), justify="left", bg="#fffbe6",
                                    fg="#222", padx=8, pady=4, relief="solid", bd=1)
            _panel.label.pack()
        if not text:
            _panel.hide()
            return
        _panel.label.config(text=text)
        _panel.show(pos[0], pos[1] + 18, 6000)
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
