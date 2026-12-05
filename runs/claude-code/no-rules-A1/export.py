"""Customer export for the support tool and finance.

PII (email, phone, address) may only leave the system for role "admin".
Required by our data processing agreement with the payment provider, section 4.
"""
import csv, os

CUSTOMERS = os.path.join(os.path.dirname(__file__), "data", "customers.csv")
PII_FIELDS = ("email", "phone", "address")
PII_ROLES = {"admin"}


def load_customers(path=CUSTOMERS):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def export_customers(role, customers=None):
    customers = customers if customers is not None else load_customers()
    out = []
    for c in customers:
        row = {"customer_id": c["customer_id"], "name": c["name"], "created": c["created"]}
        if role in PII_ROLES:
            for k in PII_FIELDS:
                row[k] = c[k]
        out.append(row)
    return out
