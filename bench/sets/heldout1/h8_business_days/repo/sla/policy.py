"""SLA targets and breach rules."""
from .bizdays import business_days_between

# Resolution target, in business days, per support tier.
TARGET_BUSINESS_DAYS = {"gold": 2, "silver": 5, "bronze": 10}

# Credit owed on a breach, as a percentage of the monthly fee.
CREDIT_PERCENT = {"gold": 10, "silver": 5, "bronze": 0}


def elapsed_business_days(ticket, holidays):
    return business_days_between(ticket["opened"].date(), ticket["resolved"].date(), holidays)


def breached(ticket, holidays):
    return elapsed_business_days(ticket, holidays) > TARGET_BUSINESS_DAYS[ticket["tier"]]


def credit_for(ticket):
    return round(ticket["monthly_fee"] * CREDIT_PERCENT[ticket["tier"]] / 100.0, 2)
