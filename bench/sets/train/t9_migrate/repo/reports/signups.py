from lib.fmt import legacy_format


def render(value):
    return "signups: " + legacy_format(
        value,
        3,
        " ",
    )
