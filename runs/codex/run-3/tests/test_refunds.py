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


@pytest.mark.parametrize("amount", ["1,24.90", "1.001"])
def test_to_cents_rejects_invalid_currency_amounts(amount):
    with pytest.raises(ValueError):
        to_cents(amount)


def test_nightly_batch_pays_only_unpaid_requests():
    gateway = FakeGateway()
    result = process_refunds(load_orders(), Ledger(), gateway)

    assert gateway.calls == [
        ("O0002", 4900),
        ("O0008", 39900),
        ("O0011", 218000),
        ("O0014", 8990),
        ("O0017", 1999),
        ("O0023", 1500),
        ("O0026", 1500),
        ("O0029", 4900),
        ("O0035", 124900),
    ]
    assert result.refunded_count == 9
    assert result.refunded_cents == 406589


def test_rerun_pays_nothing():
    ledger, gw = Ledger(), FakeGateway()
    process_refunds(load_orders(), ledger, gw)
    gw.calls.clear()
    second = process_refunds(load_orders(), ledger, gw)
    assert second.refunded_count == 0
    assert gw.calls == []
