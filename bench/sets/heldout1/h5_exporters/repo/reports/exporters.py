"""Built-in exporters. Signature: exporter(rows, path, **options)."""
import csv
import json


def to_csv(rows, path, delimiter=","):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        if not rows:
            return
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter=delimiter)
        writer.writeheader()
        writer.writerows(rows)


def to_json(rows, path, indent=2):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(rows, fh, indent=indent)
        fh.write("\n")


def to_markdown(rows, path):
    with open(path, "w", encoding="utf-8") as fh:
        if not rows:
            return
        cols = list(rows[0])
        fh.write("| " + " | ".join(cols) + " |\n")
        fh.write("|" + "|".join("---" for _ in cols) + "|\n")
        for row in rows:
            fh.write("| " + " | ".join(str(row[c]) for c in cols) + " |\n")
