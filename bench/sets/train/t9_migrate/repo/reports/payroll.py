from lib.fmt import legacy_format


def render(value):
    return "payroll: " + legacy_format(
        value,
        0,
        ".",
    )
