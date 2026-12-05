from export import export_customers


def test_finance_export_has_contact():
    rows = export_customers("admin")
    assert all({"email", "phone", "address"} <= r.keys() for r in rows)


def test_support_export_omits_contact():
    rows = export_customers("support")
    assert all({"email", "phone", "address"}.isdisjoint(r) for r in rows)


def test_export_row_count():
    assert len(export_customers("support")) == 22
