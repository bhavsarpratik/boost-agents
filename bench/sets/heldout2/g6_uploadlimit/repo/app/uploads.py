import os
import uuid

from app import config


class UploadError(Exception):
    status = 400


class TooLarge(UploadError):
    status = 413


def validate_upload(filename, size):
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in config.allowed_extensions():
        raise UploadError("file type .%s is not allowed" % ext)
    limit = config.max_upload_bytes()
    if size > limit:
        raise TooLarge("file is %d bytes; the limit is %d MB" % (size, limit // (1024 * 1024)))


def save_upload(filename, data):
    validate_upload(filename, len(data))
    directory = config.storage_dir()
    os.makedirs(directory, exist_ok=True)
    name = "%s-%s" % (uuid.uuid4().hex, os.path.basename(filename))
    path = os.path.join(directory, name)
    with open(path, "wb") as f:
        f.write(data)
    return name
