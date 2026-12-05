import importlib
from export import load_customers
from refunds import load_orders

migration = importlib.import_module("migrations.0007_dedupe_customers")


def test_migration_makes_emails_unique():
    customers, orders = load_customers(), load_orders()
    original_orders = [order.copy() for order in orders]

    result = migration.migrate(customers, orders)

    emails = [customer["email"].strip().lower() for customer in result]
    customer_ids = {customer["customer_id"] for customer in result}
    assert len(emails) == len(set(emails)) == 20
    assert len(orders) == len(original_orders)
    assert all(order["customer_id"] in customer_ids for order in orders)
    for order, original in zip(orders, original_orders):
        expected = original.copy()
        if expected["customer_id"] == "C022":
            expected["customer_id"] = "C001"
        assert order == expected
