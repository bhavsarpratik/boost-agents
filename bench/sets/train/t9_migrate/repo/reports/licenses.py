from lib.fmt import legacy_format


def render(value):
    return "licenses: " + legacy_format(
        value,
        3,
        ".",
    )
