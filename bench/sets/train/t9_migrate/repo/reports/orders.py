from lib.fmt import legacy_format

PLACES = 0
SEP = " "


def render(value):
    return "orders: " + legacy_format(value, PLACES, SEP)
