"""Version comparison for the auto-updater.

Versions are semver: MAJOR.MINOR.PATCH with an optional pre-release suffix,
e.g. "1.9.3" or "1.10.0-rc.1". A pre-release is older than the release it
precedes (1.10.0-rc.1 < 1.10.0).
"""


def version_key(version):
    """Sort key implementing semver precedence (build metadata ignored)."""
    version = version.split("+", 1)[0]
    core, _, pre = version.partition("-")
    major, minor, patch = (int(x) for x in core.split("."))
    if not pre:
        # A release sorts after every pre-release of the same core version.
        return (major, minor, patch, 1, ())
    ids = []
    for ident in pre.split("."):
        # Numeric identifiers compare numerically and sort before text ones.
        ids.append((0, int(ident), "") if ident.isdigit() else (1, 0, ident))
    return (major, minor, patch, 0, tuple(ids))


def is_newer(candidate, current):
    """True if version string `candidate` is newer than `current`."""
    return version_key(candidate) > version_key(current)
