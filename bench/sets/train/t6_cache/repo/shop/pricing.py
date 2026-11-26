from dataclasses import dataclass

from . import catalog
from .rates import convert

# Backend calls are slow in production; memoize per SKU.
_price_cache = {}
_shipping_cache = {}


@dataclass
class Ctx:
    currency: str = "USD"
    region: str = "US"


def price(sku, ctx: Ctx):
    if sku in _price_cache:
        return _price_cache[sku]
    value = convert(catalog.lookup(sku), ctx.currency)
    _price_cache[sku] = value
    return value


SHIP_PER_KG = {"US": 5.0, "EU": 9.0, "UK": 8.0}


def shipping(sku, ctx: Ctx):
    if sku in _shipping_cache:
        return _shipping_cache[sku]
    value = convert(catalog.weight(sku) * SHIP_PER_KG[ctx.region], ctx.currency)
    _shipping_cache[sku] = value
    return value


def total(sku, ctx: Ctx):
    return round(price(sku, ctx) + shipping(sku, ctx), 2)
