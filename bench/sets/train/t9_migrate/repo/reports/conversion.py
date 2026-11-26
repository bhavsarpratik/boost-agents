from lib.fmt import legacy_format


def render(value):
    return "conversion: " + legacy_format(
        value,
        2,
        ",",
    )
