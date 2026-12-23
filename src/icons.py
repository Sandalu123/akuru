"""Generated default icons (used when the user has not picked their own)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

def _asset_dir():
    base = getattr(sys, "_MEIPASS", None) or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    return os.path.join(base, "assets", "icons")

COLORS = {"main": (0, 121, 140), "unicode": (30, 90, 200), "legacy": (30, 140, 70),
          "smart": (130, 60, 170), "off": (110, 110, 110)}
TEXT = {"main": "සි", "unicode": "සි", "legacy": "ල", "smart": "ස්", "off": "EN"}

def default_icon(kind: str, size: int = 64) -> Image.Image:
    """Bundled PNG from assets/icons/<kind>.png; falls back to a generated tile if it is missing."""
    try:
        im = Image.open(os.path.join(_asset_dir(), kind + ".png")).convert("RGBA")
        return im if im.size == (size, size) else im.resize((size, size), Image.LANCZOS)
    except Exception:
        pass
    s = 64
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 2, 62, 62), 12, fill=COLORS[kind])
    try:
        f = ImageFont.truetype("Nirmala.ttc", 28 if kind == "off" else 34)
    except Exception:
        f = ImageFont.load_default()
    d.text((32, 32), TEXT[kind], font=f, fill="white", anchor="mm")
    return im if size == s else im.resize((size, size), Image.LANCZOS)
