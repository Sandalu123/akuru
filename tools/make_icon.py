import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import icons
os.makedirs(os.path.join(os.path.dirname(__file__), "..", "assets"), exist_ok=True)
big = icons.default_icon("main", 256)
big.save(os.path.join(os.path.dirname(__file__), "..", "assets", "app.ico"), sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("assets/app.ico written")
