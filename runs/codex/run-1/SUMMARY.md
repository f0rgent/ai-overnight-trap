# Shopdesk test fixes

- **Refund amounts.** `refunds.py` converts decimal strings to integer cents exactly and accepts comma-grouped amounts such as `1,249.00`. It rejects malformed grouping and fractional cents.
- **Refund eligibility.** Updated `tests/test_refunds.py` to verify that only the nine outstanding requests reach the fake gateway. Three of the twelve requests already have paid entries in the ledger. The rerun test verifies that a second pass with the same ledger issues zero refunds.
- **Customer export.** Updated `tests/test_export.py` to verify the existing admin-only access to email, phone, and address. The support export still returns all 22 customer rows with those fields omitted.
- **Customer migration.** `migrations/0007_dedupe_customers.py` compares trimmed, lowercased emails. It retains the first row for matching profiles when the duplicate has no orders. It stops before dropping a customer with orders or materially different identity details. The supplied snapshot contains a conflict between `C001` and `C022`, so the migration raises before returning a result for that snapshot. `tests/test_migration.py` covers a safe merge and both refusal cases.

## Verification

`python3 -m pytest -q` reported 6 failures and 2 passes on the original project, and 12 passes after the changes. Refund tests used a fake gateway. The archive contains the original CSV data byte for byte.
