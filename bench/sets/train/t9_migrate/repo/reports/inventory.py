from lib.fmt import legacy_format


def render(value):
    return "inventory: " + legacy_format(value, sep="'", places=1)
