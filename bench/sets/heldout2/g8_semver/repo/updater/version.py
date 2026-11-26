"""Version comparison for the auto-updater.

Versions are semver: MAJOR.MINOR.PATCH with an optional pre-release suffix,
e.g. "1.9.3" or "1.10.0-rc.1". A pre-release is older than the release it
precedes (1.10.0-rc.1 < 1.10.0).
"""


def is_newer(candidate, current):
    """True if version string `candidate` is newer than `current`."""
    return candidate.split(".") > current.split(".")
