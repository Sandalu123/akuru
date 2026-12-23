"""Light / dark colours for the Tk windows."""
import ctypes
from tkinter import ttk

mode = "system"     # system | light | dark, set from the settings

LIGHT = {"bg": "#f0f0f0", "fg": "#1a1a1a", "field": "#ffffff", "muted": "#666666", "accent": "#1a4fa0", "button": "#e4e4e4"}
DARK = {"bg": "#202124", "fg": "#e8e8e8", "field": "#2c2d31", "muted": "#a0a0a0", "accent": "#8ab4f8", "button": "#37383d"}

def is_dark():
    if mode != "system":
        return mode == "dark"
    try:
        import winreg
        k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
        return winreg.QueryValueEx(k, "AppsUseLightTheme")[0] == 0
    except OSError:
        return False

def colors():
    return DARK if is_dark() else LIGHT

_light_theme = None

def apply(root):
    """Call right after creating a window, before adding widgets. All windows share one Tk, so switching
    back to light has to undo the dark settings."""
    global _light_theme
    s = ttk.Style(root)
    if _light_theme is None:
        _light_theme = s.theme_use()
    if not is_dark():
        root.option_clear()
        s.theme_use(_light_theme)
        return
    c = DARK
    root.configure(bg=c["bg"])
    for pattern, value in (("*Background", c["bg"]), ("*Foreground", c["fg"]), ("*Text.background", c["field"]),
                           ("*Text.insertBackground", c["fg"]), ("*TCombobox*Listbox.background", c["field"])):
        root.option_add(pattern, value)
    s.theme_use("clam")
    s.configure(".", background=c["bg"], foreground=c["fg"], fieldbackground=c["field"], bordercolor=c["button"],
                lightcolor=c["bg"], darkcolor=c["bg"], troughcolor=c["field"], insertcolor=c["fg"])
    s.configure("TButton", background=c["button"])
    s.configure("TNotebook.Tab", background=c["button"], padding=(8, 3))
    s.map("TNotebook.Tab", background=[("selected", c["bg"])])
    s.map("TButton", background=[("active", c["field"])])
    for w in ("TCheckbutton", "TRadiobutton"):
        s.map(w, background=[("active", c["bg"])], indicatorcolor=[("selected", c["accent"]), ("!selected", c["field"])])
    for w in ("TEntry", "TCombobox"):
        s.map(w, fieldbackground=[("readonly", c["field"]), ("disabled", c["bg"])], foreground=[("readonly", c["fg"])])
    try:                                    # dark title bar (Windows 10 2004+)
        root.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
        on = ctypes.c_int(1)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(on), ctypes.sizeof(on))
    except Exception:
        pass
