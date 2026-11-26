"""Resolve exporter names ("csv") or import specs ("pkg.mod:func") to callables."""
import importlib

BUILTIN = {
    "csv": "reports.exporters:to_csv",
    "json": "reports.exporters:to_json",
    "md": "reports.exporters:to_markdown",
}


def get(name):
    spec = BUILTIN.get(name, name)
    module_name, _, attr = spec.partition(":")
    if not attr:
        raise ValueError("unknown exporter %r" % (name,))
    return getattr(importlib.import_module(module_name), attr)
