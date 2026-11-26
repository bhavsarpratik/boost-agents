from lib.fmt import legacy_format


def render(value):
    return "uptime: " + legacy_format(value, 3, "'")
