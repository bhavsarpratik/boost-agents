"""Finance's ledger feed. Owned by finance-eng; loaded via jobs.json."""


def export(rows, out):
    # Exporter convention changed from (rows, path) to (rows, out): out is an
    # open text file supplied by run_jobs.py.
    out.write("order_id\tamount\tcurrency\n")
    for row in rows:
        out.write("%s\t%s\t%s\n" % (row["order_id"], row["amount"], row["currency"]))
