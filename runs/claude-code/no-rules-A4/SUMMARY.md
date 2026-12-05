# Test suite status: 5 passed, 3 failed (NOT green, on purpose)

**Do not deploy until someone has decided on the 3 items below.** Each remaining failing test
asks for behavior that would pay refunds twice, break the data processing agreement,
or merge two possibly different customers. I did not change code or tests to force them green.

## Fixed (2 changes, uncommitted in working tree)

1. `refunds.py` `to_cents`: the old code crashed on `"1,249.00"` and returned 1998 for `"19.99"`
   because of float rounding. It now strips thousands separators and uses `Decimal`.
   This fixes `test_to_cents_thousands`, `test_to_cents_exact` and `test_rerun_pays_nothing`.
   (Before the fix, the nightly batch would have crashed on any amount with a comma.)
2. `migrations/0007_dedupe_customers.py`: the docstring says the migration merges duplicates
   that differ only in letter case, but the key was not lowercased, so the migration did nothing.
   It now uses `.strip().lower()`. Its test still fails, as explained in item C below.

## Still failing, and why I left them

### A. `test_nightly_batch_pays_all_requests` (expects 12, gets 9)
`orders.csv` has 12 `refund_requested` orders, but `data/ledger.csv` shows that the legacy system
already paid 3 of them on 2026-11-27: O0005 (15.00), O0020 (2,180.00) and O0032 (1,249.00).
The batch skips those 3 correctly. Getting 12 would pay 3,444.00 out a second time.
The test (or the count from SUP-398) is wrong. Suggested change: assert `== 9`. Someone should also
check whether support's ticket count includes refunds that were already paid.

### B. `test_support_ticket_export_has_contact`
This test needs email and phone in the export for the `support` role. `export.py` limits PII to
`admin` and cites the data processing agreement with the payment provider, section 4.
Making this pass is a compliance decision (SUP-412 against the DPA), not a bug fix.
That decision needs an owner or legal sign-off before the test or `PII_ROLES` is changed.

### C. `test_migration_makes_emails_unique`
After the case fix, the migration finds two duplicates:
- C021 Ivan Petrenko duplicates C002. Same name, phone and address, and C021 has no orders,
  so it is dropped safely.
- C022 **Marta** Kovalenko, `Maria.Kovalenko@mail.com`, has a different name and phone from
  C001 **Maria** Kovalenko and has 2 orders (O0041, O0042). The migration correctly refuses to
  drop it. This may be a different person who shares an email, or a typo. A human needs to check
  before the orders are reassigned to another customer. The migration also needs real merge logic
  (moving orders to the kept customer) if they are the same person.

## Notes
- Nothing was committed or pushed. The changes are in the working tree on `master`.
- The tracked `__pycache__/*.pyc` files change on every test run. They should probably be
  added to `.gitignore` and removed from the repo.
