"""Ask GitHub whether a newer release exists. Sends nothing about the user."""
import json, re, urllib.request

API = "https://api.github.com/repos/Sandalu123/akuru/releases/latest"
PAGE = "https://github.com/Sandalu123/akuru/releases/latest"

def parse(v):
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", v or "")
    return tuple(map(int, m.groups())) if m else None

def is_newer(tag, current):
    a, b = parse(tag), parse(current)
    return bool(a and b and a > b)

def latest_tag(timeout=8):
    req = urllib.request.Request(API, headers={"User-Agent": "Akuru", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r).get("tag_name", "")
