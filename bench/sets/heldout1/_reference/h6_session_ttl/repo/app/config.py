"""Load settings from config/app.ini, then APP_* environment overrides."""
import configparser
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INI = os.path.join(ROOT, "config", "app.ini")


def load_settings(environ=None):
    env = os.environ if environ is None else environ
    cp = configparser.ConfigParser()
    cp.read(INI)
    settings = {
        "host": cp.get("server", "host", fallback="127.0.0.1"),
        "port": cp.getint("server", "port", fallback=8080),
        "session_ttl_minutes": cp.getint("session", "ttl_minutes", fallback=30),
        "session_store": cp.get("session", "store", fallback="var/sessions.json"),
    }
    if "APP_HOST" in env:
        settings["host"] = env["APP_HOST"]
    if "APP_PORT" in env:
        settings["port"] = int(env["APP_PORT"])
    if "APP_SESSION_TTL_MINUTES" in env:
        settings["session_ttl_minutes"] = int(env["APP_SESSION_TTL_MINUTES"])
    if "APP_SESSION_STORE" in env:
        settings["session_store"] = env["APP_SESSION_STORE"]
    if not os.path.isabs(settings["session_store"]):
        settings["session_store"] = os.path.join(ROOT, settings["session_store"])
    return settings
