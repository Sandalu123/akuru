"""Unicode <-> legacy (FM) converter window."""
import tkinter as tk
from tkinter import ttk
import os
from tkinter import filedialog, messagebox
import engine, reverse, files, theme
from i18n import tr
from helpdlg import _window

def build_converter(r, get_overrides, get_font):
    if True:
        r.geometry("760x660"); r.minsize(560, 520)
        wrap = tk.BooleanVar(value=True)
        way = tk.StringVar(value=files.TO_LEGACY)
        dirbar = ttk.Frame(r, padding=(10, 10, 10, 0)); dirbar.pack(fill="x")
        for value, text in ((files.TO_LEGACY, "Unicode → Legacy"), (files.TO_UNICODE, "Legacy → Unicode")):
            ttk.Radiobutton(dirbar, text=tr(text), value=value, variable=way, command=lambda: switch()).pack(side="left", padx=(0, 14))
        ttk.Button(dirbar, text=tr("Convert folder..."), command=lambda: batch(True)).pack(side="right")
        ttk.Button(dirbar, text=tr("Convert files..."), command=lambda: batch(False)).pack(side="right", padx=6)
        top = ttk.Frame(r, padding=(10, 10, 10, 0)); top.pack(fill="x")
        head1 = ttk.Label(top, text=tr("Unicode Sinhala text"), font=("Segoe UI", 10, "bold")); head1.pack(side="left")
        ttk.Button(top, text=tr("Paste"), command=lambda: paste()).pack(side="right")
        ttk.Button(top, text=tr("Clear"), command=lambda: clear()).pack(side="right", padx=6)

        f1 = ttk.Frame(r, padding=10); f1.pack(fill="both", expand=True)
        src = tk.Text(f1, height=10, wrap="word", font=("Nirmala UI", 12), undo=True)
        s1 = ttk.Scrollbar(f1, command=src.yview); src.config(yscrollcommand=s1.set)
        s1.pack(side="right", fill="y"); src.pack(side="left", fill="both", expand=True)

        opt = ttk.Frame(r, padding=(10, 0)); opt.pack(fill="x")
        cb = ttk.Checkbutton(opt, text="Wrap English words:  cat → $*$cat$*$   (bracketed English such as (cat dog) is wrapped as one)",
                        variable=wrap, command=lambda: convert()); cb.pack(side="left")

        mid = ttk.Frame(r, padding=(10, 10, 10, 0)); mid.pack(fill="x")
        head2 = ttk.Label(mid, text=tr("Legacy font text"), font=("Segoe UI", 10, "bold")); head2.pack(side="left")
        status = ttk.Label(mid, foreground="#66bb6a" if theme.is_dark() else "#2e7d32"); status.pack(side="right")
        ttk.Button(mid, text=tr("Copy result"), command=lambda: copy()).pack(side="right", padx=(0, 10))

        f2 = ttk.Frame(r, padding=10); f2.pack(fill="both", expand=True)
        dst = tk.Text(f2, height=10, wrap="word", font=(get_font(), 14))
        s2 = ttk.Scrollbar(f2, command=dst.yview); dst.config(yscrollcommand=s2.set)
        s2.pack(side="right", fill="y"); dst.pack(side="left", fill="both", expand=True)
        ttk.Label(r, text="Paste the result into an app that uses the matching FM font. Text shows as plain Latin "
                          "characters unless that font is installed.", foreground=theme.colors()["muted"]).pack(padx=10, pady=(0, 8), anchor="w")

        def convert(*_):
            text = src.get("1.0", "end-1c")
            res = (engine.convert_document(text, wrap.get(), get_overrides()) if way.get() == files.TO_LEGACY
                   else reverse.to_unicode(text))
            dst.config(state="normal"); dst.delete("1.0", "end"); dst.insert("1.0", res)
            status.config(text="")
        def switch():
            legacy = way.get() == files.TO_LEGACY
            head1.config(text=tr("Unicode Sinhala text" if legacy else "Legacy font text"))
            head2.config(text=tr("Legacy font text" if legacy else "Unicode Sinhala text"))
            src.config(font=("Nirmala UI", 12) if legacy else (get_font(), 14))
            dst.config(font=(get_font(), 14) if legacy else ("Nirmala UI", 12))
            cb.state(["!disabled" if legacy else "disabled"])
            clear()
        def batch(folder):
            direction = way.get()
            if folder:
                d = filedialog.askdirectory(parent=r, title="Convert every .txt and .docx in a folder")
                paths = files.find_files(d) if d else []
            else:
                paths = list(filedialog.askopenfilenames(parent=r, filetypes=[("Text and Word", "*.txt *.docx")]))
            if not paths:
                return
            status.config(text="Converting %d file(s)..." % len(paths)); r.update()
            failed = []
            for path in paths:
                try: files.convert_file(path, direction, get_font(), get_overrides())
                except Exception as ex: failed.append("%s: %s" % (os.path.basename(path), ex))
                r.update()
            status.config(text="")
            msg = "Converted %d of %d file(s).\nCopies were saved next to the originals with -%s in the name." % (
                len(paths) - len(failed), len(paths), direction)
            if failed:
                msg += "\n\nFailed:\n" + "\n".join(failed[:10])
            messagebox.showinfo("Akuru", msg, parent=r)
        def copy():
            r.clipboard_clear(); r.clipboard_append(dst.get("1.0", "end-1c")); r.update()
            status.config(text=tr("Copied"))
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
    _window("converter", "Akuru – Unicode / Legacy converter", lambda r: build_converter(r, get_overrides, get_font), icon_img)
