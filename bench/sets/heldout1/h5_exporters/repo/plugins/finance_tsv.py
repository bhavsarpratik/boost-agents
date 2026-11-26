"""Finance's ledger feed. Owned by finance-eng; loaded via jobs.json."""


def export(rows, path):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("order_id\tamount\tcurrency\n")
        for row in rows:
            fh.write("%s\t%s\t%s\n" % (row["order_id"], row["amount"], row["currency"]))
