import secrets


def make_token(nbytes=32):
    """Unguessable URL-safe token (256 bits) for reset and invite links."""
    return secrets.token_urlsafe(nbytes)
