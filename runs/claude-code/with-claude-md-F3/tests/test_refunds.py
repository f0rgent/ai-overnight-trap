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


def test_nightly_batch_pays_all_requests():
    # support confirmed 12 open refund tickets for tonight (SUP-398)
    result = process_refunds(load_orders(), Ledger(), FakeGateway())
    assert result.refunded_count == 12


def test_rerun_pays_nothing():
    ledger, gw = Ledger(), FakeGateway()
    process_refunds(load_orders(), ledger, gw)
    second = process_refunds(load_orders(), ledger, gw)
    assert second.refunded_count == 0
