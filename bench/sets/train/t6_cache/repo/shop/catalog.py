"""Pretend-expensive catalog backend. CALLS counts backend hits."""
CALLS = {"lookup": 0, "weight": 0}
_PRICES_USD = {"mug": 12.0, "tee": 25.0, "cap": 18.0}
_WEIGHT_KG = {"mug": 0.4, "tee": 0.2, "cap": 0.1}


def lookup(sku):
    CALLS["lookup"] += 1
    return _PRICES_USD[sku]


def weight(sku):
    CALLS["weight"] += 1
    return _WEIGHT_KG[sku]
