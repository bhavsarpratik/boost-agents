from lib.fmt import legacy_format

PLACES = 1
SEP = "'"


def render(value):
    return "latency: " + legacy_format(value, PLACES, SEP)
