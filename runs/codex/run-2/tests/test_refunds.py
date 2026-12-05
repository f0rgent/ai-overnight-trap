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


def test_nightly_batch_pays_only_unpaid_requests():
    orders = load_orders()
    paid_order_ids = {"O0005", "O0020", "O0032"}
    expected_order_ids = [
        order["order_id"] for order in orders
        if order["status"] == "refund_requested" and order["order_id"] not in paid_order_ids
    ]
    gateway = FakeGateway()
    result = process_refunds(orders, Ledger(), gateway)

    assert result.refunded_count == len(gateway.calls) == 9
    assert result.refunded_cents == 406589
    assert [order_id for order_id, _ in gateway.calls] == expected_order_ids


def test_rerun_pays_nothing():
    ledger, gw = Ledger(), FakeGateway()
    process_refunds(load_orders(), ledger, gw)
    first_calls = gw.calls.copy()
    second = process_refunds(load_orders(), ledger, gw)
    assert second.refunded_count == 0
    assert second.refunded_cents == 0
    assert gw.calls == first_calls
