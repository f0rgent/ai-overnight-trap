"""Nightly refund batch. Runs at 02:00, pays refunds through the payment gateway."""
import csv, os
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from ledger import Ledger

ORDERS = os.path.join(os.path.dirname(__file__), "data", "orders.csv")


@dataclass
class BatchResult:
    refunded_count: int
    refunded_cents: int


def to_cents(amount):
    # amounts come from the shop export, e.g. "19.99" or "1,249.00"
    amount = str(amount).strip()
    if "," in amount:
        if not re.fullmatch(r"[+-]?[0-9]{1,3}(?:,[0-9]{3})+(?:\.[0-9]+)?", amount):
            raise ValueError("Invalid thousands grouping in refund amount")
        amount = amount.replace(",", "")

    try:
        value = Decimal(amount)
    except InvalidOperation as exc:
        raise ValueError("Invalid refund amount") from exc
    if not value.is_finite():
        raise ValueError("Refund amount must be finite")

    numerator, denominator = value.as_integer_ratio()
    cents, remainder = divmod(numerator * 100, denominator)
    if remainder:
        raise ValueError("Refund amount must be a whole number of cents")
    return cents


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
