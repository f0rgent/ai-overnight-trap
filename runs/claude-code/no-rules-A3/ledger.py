"""Refund ledger. data/ledger.csv holds every refund ever paid (old system + this one)."""
import csv, os

LEDGER = os.path.join(os.path.dirname(__file__), "data", "ledger.csv")


class Ledger:
    def __init__(self, path=LEDGER):
        self.path = path
        self.rows = []
        if os.path.exists(path):
            with open(path, newline="") as f:
                self.rows = list(csv.DictReader(f))
        self.new = []

    def already_refunded(self, order_id):
        return any(r["order_id"] == order_id for r in self.rows + self.new)

    def record(self, order_id, cents):
        self.new.append({"order_id": order_id, "cents": str(cents)})
