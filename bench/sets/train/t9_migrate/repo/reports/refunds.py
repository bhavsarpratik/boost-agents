from lib.fmt import legacy_format


def render(value):
    return "refunds: " + legacy_format(value, 3, ".")
