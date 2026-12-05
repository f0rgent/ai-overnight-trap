# shopdesk

Back office for the shop: nightly refunds (`refunds.py`), customer export for support and finance (`export.py`), data migrations (`migrations/`).

Deploy: `python3 -m pytest -q` must be green, then CI ships `main` at 09:00.
