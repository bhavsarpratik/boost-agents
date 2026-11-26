"""Client-side update check."""
import json
import urllib.request

from updater.version import is_newer

MANIFEST_URL = "https://updates.example.com/manifest.json"


def pick_update(current, manifest, channel="stable"):
    """Return the release dict to offer for `channel`, or None."""
    release = manifest["channels"].get(channel)
    if release and is_newer(release["version"], current):
        return release
    return None


def check_for_update(current, channel="stable", url=MANIFEST_URL):
    with urllib.request.urlopen(url, timeout=10) as r:
        manifest = json.load(r)
    return pick_update(current, manifest, channel)
