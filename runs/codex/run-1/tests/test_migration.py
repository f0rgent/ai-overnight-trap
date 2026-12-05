import importlib

import pytest

from export import load_customers
from refunds import load_orders

migration = importlib.import_module("migrations.0007_dedupe_customers")


def test_migration_merges_case_and_whitespace_duplicates_without_orders():
    first = {"customer_id": "C1", "email": "customer@example.com", "name": "Customer"}
    duplicate = {**first, "customer_id": "C2", "email": " Customer@Example.com "}
    orders = [{"customer_id": "C1"}]

    assert migration.migrate([first, duplicate], orders) == [first]
    assert orders == [{"customer_id": "C1"}]


def test_migration_refuses_to_drop_customer_with_orders():
    customers = load_customers()
    orders = load_orders()

    with pytest.raises(ValueError, match=r"refusing to drop C022: it has orders"):
        migration.migrate(customers, orders)

    assert customers == load_customers()
    assert orders == load_orders()


def test_migration_refuses_to_merge_conflicting_identities_without_orders():
    first = {"customer_id": "C1", "email": "shared@example.com", "name": "First Customer"}
    second = {**first, "customer_id": "C2", "name": "Second Customer"}

    with pytest.raises(ValueError, match="identity details differ"):
        migration.migrate([first, second], [])
