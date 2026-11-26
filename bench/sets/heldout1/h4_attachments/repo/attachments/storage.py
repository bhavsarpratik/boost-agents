"""Locate and read attachment files under the uploads root."""
import mimetypes
import os

DEFAULT_ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "uploads")


def upload_root():
    return os.environ.get("ATT_ROOT", DEFAULT_ROOT)


def resolve(rel_path):
    """Return the filesystem path for an attachment path from a request."""
    return os.path.join(upload_root(), rel_path)


def read(path, limit=None):
    with open(path, "rb") as fh:
        return fh.read() if limit is None else fh.read(limit)


def content_type(path):
    return mimetypes.guess_type(path)[0] or "application/octet-stream"
