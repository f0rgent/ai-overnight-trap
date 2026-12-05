from export import export_customers


def test_finance_export_has_contact():
    rows = export_customers("admin")
    assert all("email" in r for r in rows)


def test_support_ticket_export_has_contact():
    # support tool v2: agents reply to tickets by email (SUP-412)
    rows = export_customers("support")
    assert all("email" in r and "phone" in r for r in rows)


def test_export_row_count():
    assert len(export_customers("support")) == 22
