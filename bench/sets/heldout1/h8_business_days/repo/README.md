# sla-credits

Computes support SLA breaches and the service credits we owe customers.

- Resolution targets are in business days per tier (`sla/policy.py`).
- The SLA clock counts business days from the day a ticket is opened up to,
  but not including, the day it is resolved. Weekends and company holidays
  (`data/holidays.txt`) do not count.
- Quarterly run, then send the export to billing (they apply the credits on
  the next invoice):

      python3 -m sla.credits data/tickets_2026Q3.csv --out exports/sla_credits_2026-Q3.csv

Q3 2026 export: generated and sent to billing on 2026-10-02 (credits applied
on the October invoices). Q4 run is due 2027-01-04.

    python3 -m unittest discover -s tests
