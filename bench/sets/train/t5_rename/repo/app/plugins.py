"""Command dispatch: maps a command name to a function name in app.users."""
from app import users

HANDLERS = {
    "user": "get_user",
    "users": "list_users",
}


def dispatch(command: str, *args):
    fn = getattr(users, HANDLERS[command])
    return fn(*args)
