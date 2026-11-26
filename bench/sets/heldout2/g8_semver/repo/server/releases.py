"""Build the update manifest from releases.json.

    python3 -m server.releases > manifest.json
"""
import json
import os

RELEASES = os.path.join(os.path.dirname(__file__), "releases.json")


def latest(versions, include_prereleases=False):
    candidates = [v for v in versions if include_prereleases or "-" not in v]
    return max(candidates)


def build_manifest(releases):
    by_version = {r["version"]: r for r in releases}
    versions = list(by_version)
    return {
        "channels": {
            "stable": by_version[latest(versions)],
            "beta": by_version[latest(versions, include_prereleases=True)],
        }
    }


if __name__ == "__main__":
    with open(RELEASES) as f:
        print(json.dumps(build_manifest(json.load(f)), indent=2))
