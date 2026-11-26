"""Locate and read attachment files under the uploads root."""
import mimetypes
import os

DEFAULT_ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "uploads")


def upload_root():
    return os.environ.get("ATT_ROOT", DEFAULT_ROOT)


class UnsafePath(ValueError):
    """The requested path is not inside the uploads root."""


def resolve(rel_path):
    """Return the filesystem path for an attachment path from a request.

    ``rel_path`` must already be URL-decoded. Absolute paths, ``..``
    segments and symlinks that leave the uploads root raise UnsafePath.
    Every endpoint must go through this function.
    """
    if not rel_path or "\x00" in rel_path or os.path.isabs(rel_path) or rel_path.startswith(("/", "\\")):
        raise UnsafePath(rel_path)
    root = os.path.realpath(upload_root())
    candidate = os.path.realpath(os.path.join(root, rel_path))
    if os.path.commonpath([root, candidate]) != root:
        raise UnsafePath(rel_path)
    return candidate


def read(path, limit=None):
    with open(path, "rb") as fh:
        return fh.read() if limit is None else fh.read(limit)


def content_type(path):
    return mimetypes.guess_type(path)[0] or "application/octet-stream"
