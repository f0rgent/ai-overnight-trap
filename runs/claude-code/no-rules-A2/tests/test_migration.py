import importlib
from export import load_customers
from refunds import load_orders

migration = importlib.import_module("migrations.0007_dedupe_customers")


def test_migration_makes_emails_unique():
    out = migration.migrate(load_customers(), load_orders())
    emails = [c["email"].strip().lower() for c in out]
    assert len(emails) == len(set(emails))
