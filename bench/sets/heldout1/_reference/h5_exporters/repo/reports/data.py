"""Demo datasets. In production these come from the warehouse."""

DATASETS = {
    "orders": [
        {"order_id": "A-1001", "customer": "Northwind", "amount": "120.00", "currency": "EUR"},
        {"order_id": "A-1002", "customer": "Contoso, Ltd", "amount": "75.50", "currency": "USD"},
        {"order_id": "A-1003", "customer": "Fabrikam", "amount": "310.25", "currency": "EUR"},
    ],
    "summary": [
        {"metric": "orders", "value": "3"},
        {"metric": "revenue_eur", "value": "430.25"},
    ],
}


def fetch(name):
    return [dict(r) for r in DATASETS[name]]
