from lib.fmt import legacy_format


def render(value):
    return "churn: " + legacy_format(value, sep=",", places=3)
