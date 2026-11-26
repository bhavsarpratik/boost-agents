import configparser
import os

CONFIG_PATH = os.environ.get(
    "FILES_CONFIG", os.path.join(os.path.dirname(__file__), "..", "config", "app.ini")
)


def load():
    cp = configparser.ConfigParser()
    cp.read(CONFIG_PATH)
    return cp


def max_upload_bytes():
    return load().getint("uploads", "max_upload_mb") * 1024 * 1024


def allowed_extensions():
    raw = load().get("uploads", "allowed_extensions")
    return {e.strip().lower() for e in raw.split(",") if e.strip()}


def storage_dir():
    return os.environ.get("FILES_STORAGE") or load().get("uploads", "storage_dir")
