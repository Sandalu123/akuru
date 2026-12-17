"""Unicode -> legacy (FM) text converter window."""
import tkinter as tk
from tkinter import ttk
import engine
from helpdlg import _window

def build_converter(r, get_overrides, get_font):
    if True:
        r.geometry("760x600"); r.minsize(560, 460)
        wrap = tk.BooleanVar(value=True)
        top = ttk.Frame(r, padding=(10, 10, 10, 0)); top.pack(fill="x")
        ttk.Label(top, text="Unicode Sinhala text", font=("Segoe UI", 10, "bold")).pack(side="left")
        ttk.Button(top, text="Paste", command=lambda: paste()).pack(side="right")
        ttk.Button(top, text="Clear", command=lambda: clear()).pack(side="right", padx=6)

        f1 = ttk.Frame(r, padding=10); f1.pack(fill="both", expand=True)
        src = tk.Text(f1, height=10, wrap="word", font=("Nirmala UI", 12), undo=True)
        s1 = ttk.Scrollbar(f1, command=src.yview); src.config(yscrollcommand=s1.set)
        s1.pack(side="right", fill="y"); src.pack(side="left", fill="both", expand=True)

        opt = ttk.Frame(r, padding=(10, 0)); opt.pack(fill="x")
        ttk.Checkbutton(opt, text="Wrap English words:  cat → $*$cat$*$   (bracketed English such as (cat dog) is wrapped as one)",
                        variable=wrap, command=lambda: convert()).pack(side="left")

        mid = ttk.Frame(r, padding=(10, 10, 10, 0)); mid.pack(fill="x")
        ttk.Label(mid, text="Legacy font text", font=("Segoe UI", 10, "bold")).pack(side="left")
        status = ttk.Label(mid, foreground="#2e7d32"); status.pack(side="right")
        ttk.Button(mid, text="Copy result", command=lambda: copy()).pack(side="right", padx=(0, 10))

        f2 = ttk.Frame(r, padding=10); f2.pack(fill="both", expand=True)
        dst = tk.Text(f2, height=10, wrap="word", font=(get_font(), 14))
        s2 = ttk.Scrollbar(f2, command=dst.yview); dst.config(yscrollcommand=s2.set)
        s2.pack(side="right", fill="y"); dst.pack(side="left", fill="both", expand=True)
        ttk.Label(r, text="Paste the result into an app that uses the matching FM font. Text shows as plain Latin "
                          "characters unless that font is installed.", foreground="#666").pack(padx=10, pady=(0, 8), anchor="w")

        def convert(*_):
            text = src.get("1.0", "end-1c")
            res = engine.convert_document(text, wrap.get(), get_overrides())
            dst.config(state="normal"); dst.delete("1.0", "end"); dst.insert("1.0", res)
            status.config(text="")
        def copy():
            r.clipboard_clear(); r.clipboard_append(dst.get("1.0", "end-1c")); r.update()
            status.config(text="Copied")
        def paste():
            try: src.delete("1.0", "end"); src.insert("1.0", r.clipboard_get())
            except tk.TclError: pass
            convert()
        def clear():
            src.delete("1.0", "end"); convert(); src.focus_set()

        def on_mod(_):
            if src.edit_modified():
                src.edit_modified(False); convert()
        src.bind("<<Modified>>", on_mod)
        src.focus_set()

def open_converter(icon_img, get_overrides, get_font):
    _window("converter", "Sinhala Typer – Unicode to Legacy converter", lambda r: build_converter(r, get_overrides, get_font), icon_img)
