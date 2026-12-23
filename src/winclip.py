"""Unicode clipboard access without a window."""
import ctypes, ctypes.wintypes as wt, time

u = ctypes.WinDLL("user32"); k = ctypes.WinDLL("kernel32")
u.OpenClipboard.argtypes = [wt.HWND]
u.GetClipboardData.restype = wt.HANDLE
u.SetClipboardData.argtypes = [wt.UINT, wt.HANDLE]
k.GlobalAlloc.restype = wt.HANDLE; k.GlobalAlloc.argtypes = [wt.UINT, ctypes.c_size_t]
k.GlobalLock.restype = ctypes.c_void_p; k.GlobalLock.argtypes = [wt.HANDLE]
k.GlobalUnlock.argtypes = [wt.HANDLE]
CF_UNICODETEXT = 13

def _open():
    for _ in range(10):
        if u.OpenClipboard(None): return True
        time.sleep(0.03)
    return False

def get_text():
    if not _open(): return ""
    try:
        h = u.GetClipboardData(CF_UNICODETEXT)
        if not h: return ""
        p = k.GlobalLock(h)
        try: return ctypes.wstring_at(p) if p else ""
        finally: k.GlobalUnlock(h)
    finally:
        u.CloseClipboard()

def set_text(text):
    data = text.encode("utf-16-le") + b"\0\0"
    h = k.GlobalAlloc(0x0002, len(data))
    p = k.GlobalLock(h); ctypes.memmove(p, data, len(data)); k.GlobalUnlock(h)
    if not _open(): return False
    try:
        u.EmptyClipboard()
        return bool(u.SetClipboardData(CF_UNICODETEXT, h))
    finally:
        u.CloseClipboard()
