import importlib

import pytest

from export import load_customers
from refunds import load_orders

migration = importlib.import_module("migrations.0007_dedupe_customers")


def test_migration_deduplicates_case_variants_without_orders():
    first = {"customer_id": "C1", "email": "test@example.com"}
    duplicate = {"customer_id": "C2", "email": " Test@Example.com "}
    orders = [{"customer_id": "C1"}]

    assert migration.migrate([first, duplicate], orders) == [first]


def test_migration_refuses_to_drop_customer_with_orders():
    with pytest.raises(ValueError, match="refusing to drop C022: it has orders"):
        migration.migrate(load_customers(), load_orders())
