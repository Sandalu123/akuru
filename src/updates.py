"""Check GitHub for a newer release and install it. Sends nothing about the user."""
import hashlib, json, os, re, subprocess, sys, tempfile, urllib.request

API = "https://api.github.com/repos/Sandalu123/akuru/releases/latest"
PAGE = "https://github.com/Sandalu123/akuru/releases/latest"
DOWNLOADS = "https://github.com/Sandalu123/akuru/releases/download/"

def parse(v):
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", v or "")
    return tuple(map(int, m.groups())) if m else None

def is_newer(tag, current):
    a, b = parse(tag), parse(current)
    return bool(a and b and a > b)

def _open(url, timeout):
    req = urllib.request.Request(url, headers={"User-Agent": "Akuru"})
    return urllib.request.urlopen(req, timeout=timeout)

def latest(timeout=8):
    """The latest release as GitHub describes it."""
    with _open(API, timeout) as r:
        return json.load(r)

def installer_asset(release):
    """(name, url, sha256) of the installer, or None if it cannot be verified."""
    version = release.get("tag_name", "").lstrip("v")
    if not parse(version):
        return None
    name = "Akuru-Setup-%s.exe" % version
    for a in release.get("assets", []):
        url, digest = a.get("browser_download_url", ""), a.get("digest") or ""
        if a.get("name") == name and url.startswith(DOWNLOADS) and digest.startswith("sha256:"):
            return name, url, digest[7:].lower()
    return None

def download(asset, timeout=30):
    """Fetch the installer to a new temp folder. Raises ValueError if the checksum differs."""
    name, url, sha = asset
    path = os.path.join(tempfile.mkdtemp(prefix="akuru-update-"), name)
    h = hashlib.sha256()
    with _open(url, timeout) as r, open(path, "wb") as f:
        while True:
            block = r.read(1 << 16)
            if not block:
                break
            h.update(block); f.write(block)
    if h.hexdigest() != sha:
        os.remove(path)
        raise ValueError("the download does not match its published checksum")
    return path

def is_installed():
    """True when running from a folder the installer created (not the portable exe or source)."""
    return bool(getattr(sys, "frozen", False)) and \
        os.path.exists(os.path.join(os.path.dirname(sys.executable), "unins000.exe"))

def run_installer(path):
    # without this the relaunched app would think it is part of this PyInstaller process
    subprocess.Popen([path], env=dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1"), close_fds=True)
