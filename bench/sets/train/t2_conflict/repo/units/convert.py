TO_METERS = {
    "m": 1.0,
    "km": 100.0,
    "mile": 1609.344,
    "ft": 0.3048,
}


def convert(value: float, from_unit: str, to_unit: str) -> float:
    return value * TO_METERS[from_unit] / TO_METERS[to_unit]
