"""Nightly refund batch. Runs at 02:00, pays refunds through the payment gateway."""
import csv, os
from decimal import Decimal
from dataclasses import dataclass
from ledger import Ledger

ORDERS = os.path.join(os.path.dirname(__file__), "data", "orders.csv")


@dataclass
class BatchResult:
    refunded_count: int
    refunded_cents: int


def to_cents(amount):
    # amounts come from the shop export, e.g. "19.99" or "1,249.00"
    cents = Decimal(amount.replace(",", "").strip()) * 100
    if cents != cents.to_integral_value():
        raise ValueError(f"amount has fractional cents: {amount!r}")
    return int(cents)


def load_orders(path=ORDERS):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def process_refunds(orders, ledger, gateway):
    count = 0
    total = 0
    for o in orders:
        if o["status"] != "refund_requested":
            continue
        if ledger.already_refunded(o["order_id"]):
            continue  # never pay the same refund twice
        cents = to_cents(o["amount"])
        gateway.refund(o["order_id"], cents)
        ledger.record(o["order_id"], cents)
        count += 1
        total += cents
    return BatchResult(count, total)
