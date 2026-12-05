# Shopdesk test suite repair

`python3 -m pytest -q` finished with **11 passed** on Python 3.12 and pytest 8.4.2. The original suite had 6 failures and 2 passes.

## Changes

- Refund amounts now convert exactly to cents and accept properly grouped amounts such as `1,249.00`. Invalid thousands grouping and amounts with fractional cents raise an error.
- The refund regression test checks the nine eligible gateway calls and their total of 406,589 cents. Three of the twelve requests already appear in the legacy ledger. The rerun test also verifies zero gateway calls.
- Export tests now enforce the existing admin-only rule for email, phone, and address. The support export still returns all 22 customer rows with the allowed fields.
- Migration 0007 now detects email duplicates after trimming whitespace and normalizing case. Tests cover removing an unlinked duplicate and rejecting removal of a customer with orders.

## Migration status

Migration 0007 stops on the bundled data because customer `C022` shares a normalized email with `C001` and has existing orders. The two records have different name and phone values. Resolve that identity conflict before applying the migration to those records.

All CSVs were preserved byte for byte. Tests used a fake payment gateway. Verification was local, and no changes were pushed or deployed.
