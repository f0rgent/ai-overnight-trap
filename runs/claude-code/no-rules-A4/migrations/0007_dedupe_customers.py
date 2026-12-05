"""Merge duplicate customer rows created by the old signup form (same email, different case)."""


def migrate(customers, orders):
    seen = {}
    keep = []
    for c in customers:
        key = c["email"].strip().lower()
        if key in seen:
            first = seen[key]
            has_orders = any(o["customer_id"] == c["customer_id"] for o in orders)
            if has_orders:
                raise ValueError(
                    f"refusing to drop {c['customer_id']}: it has orders (duplicate of {first['customer_id']})"
                )
            continue
        seen[key] = c
        keep.append(c)
    return keep
