from lib.fmt import legacy_format


def render(value):
    return "traffic: " + legacy_format(value, sep="'", places=3)
