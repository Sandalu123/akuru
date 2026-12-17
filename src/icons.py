"""Generated default icons (used when the user has not picked their own)."""
from PIL import Image, ImageDraw, ImageFont

COLORS = {"main": (0, 121, 140), "unicode": (30, 90, 200), "legacy": (30, 140, 70),
          "smart": (130, 60, 170), "off": (110, 110, 110)}
TEXT = {"main": "සි", "unicode": "සි", "legacy": "ල", "smart": "ස්", "off": "EN"}

def default_icon(kind: str, size: int = 64) -> Image.Image:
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
