"""Dictionary window: look a word up in either direction."""
import tkinter as tk
from tkinter import ttk
import meanings, suggest, theme
from helpdlg import _window
from i18n import tr

def open_dictionary(icon_img, to_sinhala_keys):
    def build(r):
        r.geometry("520x420")
        top = ttk.Frame(r, padding=10); top.pack(fill="x")
        word = tk.StringVar()
        entry = ttk.Entry(top, textvariable=word, font=("Nirmala UI", 13)); entry.pack(fill="x")
        ttk.Label(r, text=tr("Type a Sinhala or English word, or Singlish such as ammaa."),
                  foreground=theme.colors()["muted"]).pack(anchor="w", padx=10)
        out = tk.Text(r, wrap="word", font=("Nirmala UI", 12), state="disabled"); out.pack(fill="both", expand=True, padx=10, pady=10)
        def search(*_):
            w = word.get().strip()
            parts = []
            if w:
                keys = [w] + ([to_sinhala_keys(w)] if w.isascii() else [])
                # then common words that start with it
                keys += [s for k in keys if not k.isascii() for s in suggest.lookup(k, 8)]
                for key in dict.fromkeys(keys):
                    found = meanings.lookup(key, 30)
                    if found:
                        parts.append(key + "\n  • " + "\n  • ".join(found))
                if not parts:
                    parts = [tr("No meaning found.")]
            out.config(state="normal"); out.delete("1.0", "end"); out.insert("1.0", "\n\n".join(parts)); out.config(state="disabled")
        def wait():
            meanings.load()
            search()
        word.trace_add("write", search)
        entry.focus_set()
        r.after(100, wait)
    _window("dictionary", "Akuru – " + tr("Dictionary"), build, icon_img)
