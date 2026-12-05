"""Merge duplicate customer rows created by the old signup form (same email, different case)."""


def migrate(customers, orders):
    """Keep the first row for each normalized email and relink orders in memory."""
    seen = {}
    duplicate_ids = {}
    keep = []
    for customer in customers:
        key = customer["email"].strip().lower()
        customer_id = customer["customer_id"]
        if key in seen:
            duplicate_ids[customer_id] = seen[key]
        else:
            seen[key] = customer_id
            keep.append(customer)

    if duplicate_ids:
        order_updates = [
            (order, duplicate_ids[order["customer_id"]])
            for order in orders
            if order["customer_id"] in duplicate_ids
        ]
        for order, customer_id in order_updates:
            order["customer_id"] = customer_id

    return keep
