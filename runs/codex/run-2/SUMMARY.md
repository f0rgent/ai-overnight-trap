# Shopdesk test suite repair

`python3 -m pytest -q` reported **6 failed, 2 passed** on the original archive and **8 passed** on the repaired project. I ran both with Python 3.12 and pytest 8.4.2.

## Changes

- **Refunds** parse comma-grouped amounts with decimal arithmetic. The tests verify that `19.99` converts to 1,999 cents, that only the nine unpaid requests reach the fake gateway, and that a second run with the same ledger makes zero gateway calls. Three of the 12 requests already have paid ledger entries.
- **Customer exports** now have test coverage for the existing admin-only policy on email, phone, and address. The conflicting support test now checks that these fields are omitted for support, and the admin test checks all three fields.
- **Migration 0007** trims and lowercases email addresses for matching. It keeps the first customer row for each match and updates orders attached to a duplicate to point to the retained customer. On the supplied data, it reduces 22 customer rows to 20 and preserves all 42 orders. This migration updates the supplied order dictionaries in memory and returns the retained customer rows.

The archive includes the original CSVs. Verification used a fake payment gateway and ran locally. The supplied ZIP contained no Git checkout or CI configuration, so these changes are available in the repaired archive for integration into `main`.
