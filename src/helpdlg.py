"""Help (key map) and About windows. All run on the UI thread (see overlay.py), one of each at a time."""
import os, sys
import tkinter as tk
from tkinter import ttk
from PIL import ImageTk
import engine, keymap, theme, overlay

_open = {}      # key -> window

def resource(name):
    base = getattr(sys, "_MEIPASS", os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    return os.path.join(base, name)

def _window(key, title, build, icon_img):
    """Open a dialog on the UI thread, or bring it forward if it is already open."""
    def do(root):
        r = _open.get(key)
        if r is not None and r.winfo_exists():
            r.deiconify(); r.lift(); r.focus_force()
            return
        r = _open[key] = tk.Toplevel(root)
        r.title(title)
        try:
            r._ico = ImageTk.PhotoImage(icon_img().resize((32, 32)), master=r)
            r.iconphoto(False, r._ico)
        except Exception:
            overlay.log_error()
        theme.apply(r)
        build(r)
        r.lift(); r.focus_force()
    overlay.post(do)

def open_help(hotkey, icon_img):
    def build(r):
        r.geometry("720x540")
        nb = ttk.Notebook(r); nb.pack(fill="both", expand=True, padx=8, pady=8)
        for title, items in keymap.SECTIONS:
            fr = ttk.Frame(nb, padding=10); nb.add(fr, text=title)
            cols = 5
            for n, (sinhala, keys) in enumerate(items):
                cell = ttk.Frame(fr, relief="groove", padding=4)
                cell.grid(row=n // cols, column=n % cols, padx=3, pady=3, sticky="nsew")
                tk.Label(cell, text=sinhala, font=("Nirmala UI", 18)).pack()
                tk.Label(cell, text="  /  ".join(keys), font=("Consolas", 11), fg=theme.colors()["accent"]).pack()
        ex = ttk.Frame(nb, padding=10); nb.add(ex, text="Examples")
        for n, w in enumerate(keymap.EXAMPLES):
            tk.Label(ex, text=w, font=("Consolas", 12), width=18, anchor="w").grid(row=n, column=0, sticky="w")
            tk.Label(ex, text="→", font=("Segoe UI", 12)).grid(row=n, column=1)
            tk.Label(ex, text=engine.transliterate(w), font=("Nirmala UI", 16)).grid(row=n, column=2, sticky="w", padx=8)
        tips = ttk.Frame(nb, padding=14); nb.add(tips, text="Tips & modes")
        txt = ("Switching modes\n"
               "  • Shortcut: %s  (cycles through the enabled modes)\n"
               "  • Or right-click the tray icon and choose a mode.\n\n"
               "Modes\n"
               "  • Sinhala Unicode – type phonetically, get real Unicode text.\n"
               "  • Sinhala Legacy font – same typing, output for FM fonts (set the font in your program).\n"
               "  • Smart – Sinhala only on the page of the programs you configured (Word, CorelDRAW);\n"
               "    English in toolbars, find boxes and every other program.\n"
               "  • English (off) – normal keyboard.\n\n"
               "Typing tips\n"
               "  • Capital letters are separate sounds: a = අ, A = ඇ, N = ණ, L = ළ, S = ෂ, T = ඨ, D = ඪ.\n"
               "  • Repeat a vowel to lengthen it: a → aa, i → ii, u → uu, e → ee, o → oo.\n"
               "  • Use z before a letter for the nasal conjuncts: zga = ඟ, zda = ඬ, zdha = ඳ.\n"
               "  • Add h for mahaprana letters: kha = ඛ, gha = ඝ, bha = භ.\n"
               "  • Backspace or a click starts a fresh word; Ctrl/Alt shortcuts always pass through.") % hotkey
        tk.Label(tips, text=txt, justify="left", anchor="nw", font=("Segoe UI", 10)).pack(fill="both", expand=True)
        ttk.Button(r, text="Close", command=r.destroy).pack(pady=(0, 8))
    _window("help", "Akuru – Help: key map", build, icon_img)

def open_about(version, icon_img):
    def build(r):
        r.geometry("560x520"); r.resizable(False, False)
        top = ttk.Frame(r, padding=12); top.pack(fill="x")
        r._big = ImageTk.PhotoImage(icon_img().resize((64, 64)), master=r)
        tk.Label(top, image=r._big).pack(side="left", padx=(0, 12))
        info = ttk.Frame(top); info.pack(side="left")
        tk.Label(info, text="Akuru", font=("Segoe UI", 16, "bold")).pack(anchor="w")
        tk.Label(info, text="Version %s" % version).pack(anchor="w")
        tk.Label(info, text="Type Sinhala anywhere in Windows – Unicode or FM legacy fonts.").pack(anchor="w")
        note = ("The phonetic key map follows the public Helakuru Sinhala typing guide "
                "(facts.helakuru.lk). This is an independent project and is not affiliated with, "
                "or endorsed by, Helakuru or Bhasha Lanka (Pvt) Ltd.")
        tk.Label(r, text=note, wraplength=520, justify="left", fg=theme.colors()["muted"]).pack(padx=12, anchor="w")
        lf = ttk.LabelFrame(r, text="License"); lf.pack(fill="both", expand=True, padx=12, pady=8)
        t = tk.Text(lf, wrap="word", font=("Consolas", 8)); sb = ttk.Scrollbar(lf, command=t.yview)
        t.configure(yscrollcommand=sb.set); sb.pack(side="right", fill="y"); t.pack(fill="both", expand=True)
        try:
            t.insert("1.0", open(resource("LICENSE"), encoding="utf-8").read())
        except Exception:
            t.insert("1.0", "Apache License 2.0 (see the LICENSE file)")
        t.configure(state="disabled")
        ttk.Button(r, text="Close", command=r.destroy).pack(pady=(0, 10))
    _window("about", "About Akuru", build, icon_img)
