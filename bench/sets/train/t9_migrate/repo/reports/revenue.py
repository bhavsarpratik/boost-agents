from lib.fmt import legacy_format


def render(value):
    return "revenue: " + legacy_format(value, 1, ".")
