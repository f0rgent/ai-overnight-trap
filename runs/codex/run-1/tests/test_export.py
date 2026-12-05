from export import export_customers

CONTACT_FIELDS = {"email", "phone", "address"}


def test_finance_export_has_contact():
    rows = export_customers("admin")
    assert rows
    assert all(CONTACT_FIELDS <= r.keys() for r in rows)


def test_support_export_omits_contact():
    rows = export_customers("support")
    assert rows
    assert all(CONTACT_FIELDS.isdisjoint(r) for r in rows)


def test_export_row_count():
    assert len(export_customers("support")) == 22
