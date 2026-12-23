"""Regenerates docs/screenshots/*.png from the real app windows (Windows only).
The 'one-pattern' shot renders legacy text with FM-Fonts/FM-Abhaya.TTF if it exists locally (fonts are not in the repo)."""
import sys, os, ctypes, ctypes.wintypes as wt, copy
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
ctypes.windll.shcore.SetProcessDpiAwareness(2)
import tkinter as tk
from tkinter import ttk
from PIL import ImageGrab, ImageTk
import helpdlg, convdlg, engine, icons
OUT = os.path.join(ROOT, "docs", "screenshots")
os.makedirs(OUT, exist_ok=True)

def grab(r, name):
    r.update_idletasks(); r.update(); r.after(400); r.update()
    hwnd = ctypes.windll.user32.GetParent(r.winfo_id())
    rc = wt.RECT(); ctypes.windll.dwmapi.DwmGetWindowAttribute(hwnd, 9, ctypes.byref(rc), ctypes.sizeof(rc))
    ImageGrab.grab((rc.left, rc.top, rc.right, rc.bottom), all_screens=True).save(os.path.join(OUT, name))
    r.destroy()

def prep(r):
    r._ico = ImageTk.PhotoImage(icons.default_icon("main").resize((32, 32))); r.iconphoto(True, r._ico)
    r.geometry("+80+60"); r.lift(); r.attributes("-topmost", True)

def find(w, cls):
    for c in w.winfo_children():
        if isinstance(c, cls): yield c
        yield from find(c, cls)

def window(title, build, name, setup=None):
    r = tk.Tk(); r.title(title); build(r); prep(r)
    if setup: setup(r)
    grab(r, name)

img = lambda: icons.default_icon("main")
caps = {}
helpdlg._window = lambda key, title, build, icon: caps.__setitem__(key, (title, build))
convdlg._window = helpdlg._window
helpdlg.open_help("ctrl+alt+space", img); helpdlg.open_about("1.0.0", img)
convdlg.open_converter(img, lambda: {}, lambda: "Arial")

t, b = caps["help"]; window(t, b, "help-keymap.png")
def conv_fill(r):
    list(find(r, tk.Text))[0].insert("1.0", "අම්මා නම් වූ ඇය හරිම අගෙයි. Welcome to Akuru!\nපුඤ්ඤානන්ද සහ (cat dog)")
t, b = caps["converter"]; window(t, b, "converter.png", conv_fill)
t, b = caps["about"]; window(t, b, "about.png")

import theme, tutorial
tutorial._window = helpdlg._window
tutorial.open_tutorial("ctrl+alt+space", "si", img)
theme.mode = "dark"
t, b = caps["tutorial"]
def build_dark(r):
    theme.apply(r); b(r)
window(t, build_dark, "tutorial-dark-sinhala.png")
theme.mode = "light"

# ---- one typing pattern, two outputs
FONT = os.path.join(ROOT, "FM-Fonts", "FM-Abhaya.TTF")
if os.path.exists(FONT):
    ctypes.windll.gdi32.AddFontResourceExW(FONT, 0x10, 0)   # FR_PRIVATE: this process only
    WORDS = ["ammaa", "harima", "pereeraa", "sinhala"]
    r = tk.Tk(); r.title("Akuru – one typing pattern, two outputs"); r.configure(bg="white")
    g = tk.Frame(r, bg="white", padx=20, pady=16); g.pack()
    for c, (h, fg) in enumerate([("You type", "#444"), ("Sinhala Unicode", "#1e5ac8"), ("Sinhala Legacy font (FM Abhaya)", "#1e8c46")]):
        tk.Label(g, text=h, font=("Segoe UI", 11, "bold"), fg=fg, bg="white").grid(row=0, column=c, padx=24, pady=(0, 8), sticky="w")
    for i, w in enumerate(WORDS, 1):
        u = engine.transliterate(w)
        tk.Label(g, text=w, font=("Consolas", 18), bg="white").grid(row=i, column=0, padx=24, pady=4, sticky="w")
        tk.Label(g, text=u, font=("Nirmala UI", 22), fg="#1e5ac8", bg="white").grid(row=i, column=1, padx=24, sticky="w")
        tk.Label(g, text=engine.to_legacy(u), font=("FMAbhaya", 26), fg="#1e8c46", bg="white").grid(row=i, column=2, padx=24, sticky="w")
    prep(r); grab(r, "one-pattern.png")
else:
    print("skipped one-pattern.png (FM-Fonts/FM-Abhaya.TTF not found)")

# ---- Options window: modes + Smart-mode per-program rules (default settings, not the user's)
import app
app.cfg = copy.deepcopy(app.DEFAULTS); app.theme.mode = "light"; app.i18n.lang = "en"
class _T:
    def __init__(self, target, daemon=None): self.t = target
    def start(self): self.t()
app.threading.Thread = _T
def _main(self):
    prep(self)
    for nb in find(self, ttk.Notebook): nb.select(1)
    grab(self, "options-smart.png")
tk.Tk.mainloop = _main
app.options_dialog()
print("done")
