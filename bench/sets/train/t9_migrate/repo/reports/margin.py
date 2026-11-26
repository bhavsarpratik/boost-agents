from lib.fmt import legacy_format

PLACES = 1
SEP = "'"


def render(value):
    return "margin: " + legacy_format(value, PLACES, SEP)
