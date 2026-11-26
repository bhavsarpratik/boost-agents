from lib.fmt import legacy_format


def render(value):
    return "storage: " + legacy_format(value, sep="'", places=3)
