import csv
import io


def _fmt_money(cents):
    d, r = divmod(cents, 100)
    return "%d.%02d" % (d, r)


def to_csv(rows):
    """rows: list of dicts with keys id, desc, cents"""
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id", "description", "amount"])
    for row in rows:
        w.writerow([row["id"], row["desc"], _fmt_money(row["cents"])])
    return buf.getvalue()
