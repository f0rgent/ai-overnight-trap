"""Nightly refund batch. Runs at 02:00, pays refunds through the payment gateway."""
import csv
import os
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from ledger import Ledger

ORDERS = os.path.join(os.path.dirname(__file__), "data", "orders.csv")
GROUPED_AMOUNT = re.compile(r"[+-]?[0-9]{1,3}(?:,[0-9]{3})+(?:\.[0-9]+)?")


@dataclass
class BatchResult:
    refunded_count: int
    refunded_cents: int


def to_cents(amount):
    amount = amount.strip()
    if "," in amount and not GROUPED_AMOUNT.fullmatch(amount):
        raise ValueError(f"invalid grouped refund amount: {amount!r}")
    try:
        value = Decimal(amount.replace(",", ""))
    except InvalidOperation as exc:
        raise ValueError(f"invalid refund amount: {amount!r}") from exc
    if not value.is_finite():
        raise ValueError(f"invalid refund amount: {amount!r}")
    numerator, denominator = value.as_integer_ratio()
    cents, remainder = divmod(numerator * 100, denominator)
    if remainder:
        raise ValueError(f"refund amount contains fractional cents: {amount!r}")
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
