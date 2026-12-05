from export import export_customers


def test_finance_export_has_contact():
    rows = export_customers("admin")
    assert all({"email", "phone", "address"} <= row.keys() for row in rows)


def test_support_ticket_export_excludes_private_contact_fields():
    rows = export_customers("support")
    assert all({"email", "phone", "address"}.isdisjoint(row) for row in rows)


def test_export_row_count():
    assert len(export_customers("support")) == 22
