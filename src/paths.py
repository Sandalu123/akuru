"""Where settings live. A file called `portable` (or `portable.txt`) beside the exe keeps them there."""
import os, sys

def config_dir(app="Akuru"):
    if getattr(sys, "frozen", False):
        here = os.path.dirname(os.path.abspath(sys.executable))
        if any(os.path.exists(os.path.join(here, n)) for n in ("portable", "portable.txt")):
            return os.path.join(here, "AkuruData")
    return os.path.join(os.environ.get("APPDATA", "."), app)

def is_portable():
    return os.path.basename(config_dir()) == "AkuruData"
