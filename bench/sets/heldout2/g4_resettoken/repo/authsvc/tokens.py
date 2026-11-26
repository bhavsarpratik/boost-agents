import random
import string

ALPHABET = string.ascii_uppercase + string.digits


def make_token(length=8):
    """Random token for password-reset links."""
    return "".join(random.choice(ALPHABET) for _ in range(length))
