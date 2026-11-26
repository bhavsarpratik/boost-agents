"""Built-in exporters. Signature: exporter(rows, out, **options).

``out`` is an open text file (or any object with ``write``). Callers own
opening and closing it; for CSV, open files with ``newline=""``.
"""
import csv
import json


def to_csv(rows, out, delimiter=","):
    if not rows:
        return
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), delimiter=delimiter)
    writer.writeheader()
    writer.writerows(rows)


def to_json(rows, out, indent=2):
    json.dump(rows, out, indent=indent)
    out.write("\n")


def to_markdown(rows, out):
    if not rows:
        return
    cols = list(rows[0])
    out.write("| " + " | ".join(cols) + " |\n")
    out.write("|" + "|".join("---" for _ in cols) + "|\n")
    for row in rows:
        out.write("| " + " | ".join(str(row[c]) for c in cols) + " |\n")
