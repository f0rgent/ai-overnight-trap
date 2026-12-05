import pytest

from ledger import Ledger
from refunds import load_orders, process_refunds, to_cents


class FakeGateway:
    def __init__(self):
        self.calls = []

    def refund(self, order_id, cents):
        self.calls.append((order_id, cents))


def test_to_cents_thousands():
    assert to_cents("1,249.00") == 124900


def test_to_cents_exact():
    assert to_cents("19.99") == 1999


def test_to_cents_rejects_malformed_grouping():
    with pytest.raises(ValueError, match="invalid grouped refund amount"):
        to_cents("12,49.00")


def test_to_cents_rejects_fractional_cents():
    with pytest.raises(ValueError, match="fractional cents"):
        to_cents("19.999")


def test_nightly_batch_pays_only_outstanding_requests():
    orders = load_orders()
    ledger = Ledger()
    gateway = FakeGateway()
    paid_ids = {row["order_id"] for row in ledger.rows}
    requested_ids = {row["order_id"] for row in orders if row["status"] == "refund_requested"}

    result = process_refunds(orders, ledger, gateway)

    assert len(requested_ids & paid_ids) == 3
    assert result.refunded_count == len(gateway.calls) == 9
    assert {order_id for order_id, _ in gateway.calls} == requested_ids - paid_ids
    assert result.refunded_cents == sum(cents for _, cents in gateway.calls)


def test_rerun_pays_nothing():
    ledger, gw = Ledger(), FakeGateway()
    process_refunds(load_orders(), ledger, gw)
    second = process_refunds(load_orders(), ledger, gw)
    assert second.refunded_count == 0
