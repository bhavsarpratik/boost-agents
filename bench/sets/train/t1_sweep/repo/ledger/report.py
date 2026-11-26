from .money import cents_to_str


def balance_line(name: str, entries: list[int]) -> str:
    return f"{name}: {cents_to_str(sum(entries))}"


def statement(entries: list[tuple[str, int]]) -> str:
    lines = [f"{desc:<20}{cents_to_str(amount):>12}" for desc, amount in entries]
    lines.append(f"{'TOTAL':<20}{cents_to_str(sum(a for _, a in entries)):>12}")
    return "\n".join(lines)
