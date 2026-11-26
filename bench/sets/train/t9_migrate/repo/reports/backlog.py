from lib.fmt import legacy_format


def render(value):
    return "backlog: " + legacy_format(value, 2, "'")
