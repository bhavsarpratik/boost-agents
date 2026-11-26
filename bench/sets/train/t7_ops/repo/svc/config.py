import os


def load_config():
    return {
        "host": os.environ.get("SVC_HOST", "127.0.0.1"),
        "port": int(os.environ.get("SVC_PORT", "8000")),
    }
