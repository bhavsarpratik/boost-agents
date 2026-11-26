from lib.fmt import legacy_format

PLACES = 2
SEP = ","


def render(value):
    return "tickets: " + legacy_format(value, PLACES, SEP)
