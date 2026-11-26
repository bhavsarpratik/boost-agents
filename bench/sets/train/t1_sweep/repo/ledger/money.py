"""Money helpers. Amounts are integer cents."""


def cents_to_str(cents: int) -> str:
    dollars, rem = divmod(cents, 100)
    return f"{dollars}.{rem:02d}"
