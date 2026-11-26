import warnings


def legacy_format(value, places, sep):
    """DEPRECATED: use format_number(value, *, decimals=2, thousands=",")."""
    warnings.warn("legacy_format is deprecated", DeprecationWarning, stacklevel=2)
    return format_number(value, decimals=places, thousands=sep)


def format_number(value, *, decimals=2, thousands=","):
    s = f"{value:,.{decimals}f}"
    return s.replace(",", thousands) if thousands != "," else s
