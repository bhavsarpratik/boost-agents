_USERS = {1: {"id": 1, "name": "Ada"}, 2: {"id": 2, "name": "Linus"}}


def get_user(user_id: int) -> dict:
    """Return the user record or raise KeyError."""
    return _USERS[user_id]


def list_users() -> list[dict]:
    return list(_USERS.values())
