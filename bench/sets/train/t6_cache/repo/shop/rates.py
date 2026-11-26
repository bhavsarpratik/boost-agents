RATES = {"USD": 1.0, "EUR": 0.9, "GBP": 0.8}


def convert(amount_usd, currency):
    return round(amount_usd * RATES[currency], 2)
