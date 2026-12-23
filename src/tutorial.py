"""Short lesson shown on the first run and from the tray menu."""
import tkinter as tk
from tkinter import ttk
from i18n import tr
from helpdlg import _window

def pages(hotkey, lang):
    if lang == "si":
        return [
            ("ආයුබෝවන්!", "Akuru taskbar එකේ දකුණු පසින් (tray) ක්‍රියාත්මක වේ.\nක්‍රමය තේරීමට එහි අයිකනය මත දකුණු ක්ලික් කරන්න.", ""),
            ("ශබ්දය අනුව ටයිප් කරන්න", "පහත කොටුවේ ammaa ලෙස ටයිප් කරන්න. 'අම්මා' ලැබිය යුතුයි.\nඊළඟට lankaava උත්සාහ කරන්න.", "try"),
            ("ක්‍රම මාරු කිරීම", "%s ඔබා Unicode, Legacy, Smart සහ English අතර මාරු වන්න." % hotkey, "try"),
            ("තව දේ", "Ctrl+Alt+Z - අවසන් වචනය නිවැරදි කරන්න\nCtrl+Alt+V / U - clipboard පරිවර්තනය\nසම්පූර්ණ යතුරු සිතියම: tray මෙනුවේ 'උදව්'.", ""),
        ]
    return [
        ("Welcome to Akuru", "Akuru runs in the tray at the right end of the taskbar.\nRight-click its icon to choose a mode.", ""),
        ("Type the way it sounds", "Type ammaa in the box below and you should get අම්මා.\nThen try lankaava.", "try"),
        ("Switching modes", "Press %s to cycle between Unicode, Legacy, Smart and English." % hotkey, "try"),
        ("More", "Ctrl+Alt+Z - fix the last word\nCtrl+Alt+V / U - convert the clipboard\nThe full key map is under Help in the tray menu.", ""),
    ]

def open_tutorial(hotkey, lang, icon_img):
    def build(r):
        r.geometry("560x340"); r.resizable(False, False)
        steps = pages(hotkey, lang)
        at = [0]
        title = tk.Label(r, font=("Nirmala UI", 15, "bold")); title.pack(anchor="w", padx=16, pady=(14, 6))
        body = tk.Label(r, font=("Nirmala UI", 11), justify="left", wraplength=520); body.pack(anchor="w", padx=16)
        practice = tk.Text(r, height=3, font=("Nirmala UI", 14), wrap="word")
        bar = ttk.Frame(r); bar.pack(side="bottom", fill="x", padx=16, pady=12)
        def show():
            head, text, extra = steps[at[0]]
            title.config(text=head); body.config(text=text)
            if extra == "try":
                practice.pack(fill="x", padx=16, pady=10); practice.focus_set()
            else:
                practice.pack_forget()
            back.state(["disabled" if at[0] == 0 else "!disabled"])
            nxt.config(text=tr("Finish" if at[0] == len(steps) - 1 else "Next"))
        def move(step):
            if at[0] + step >= len(steps):
                r.destroy(); return
            at[0] = max(0, at[0] + step); show()
        nxt = ttk.Button(bar, command=lambda: move(1)); nxt.pack(side="right")
        back = ttk.Button(bar, text=tr("Back"), command=lambda: move(-1)); back.pack(side="right", padx=8)
        show()
    _window("tutorial", "Akuru – " + tr("Tutorial"), build, icon_img)
