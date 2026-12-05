"""Merge duplicate customer rows created by the old signup form (same email, different case)."""

IDENTITY_FIELDS = ("name", "phone", "address")


def migrate(customers, orders):
    customer_ids_with_orders = {o["customer_id"] for o in orders}
    seen = {}
    keep = []
    for c in customers:
        key = c["email"].strip().lower()
        if not key:
            keep.append(c)
            continue
        if key in seen:
            first = seen[key]
            if c["customer_id"] in customer_ids_with_orders:
                raise ValueError(
                    f"refusing to drop {c['customer_id']}: it has orders (duplicate of {first['customer_id']})"
                )
            if any(
                (c.get(field) or "").strip().casefold() != (first.get(field) or "").strip().casefold()
                for field in IDENTITY_FIELDS
            ):
                raise ValueError(
                    f"refusing to drop {c['customer_id']}: identity details differ from {first['customer_id']}"
                )
            continue
        seen[key] = c
        keep.append(c)
    return keep
