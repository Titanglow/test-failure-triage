import json

from sut.exporter import export_daily


def test_export_daily_stats():
    path = export_daily({"runs": 12, "failed": 1}, "2026-12-24")
    with open(path, encoding="utf-8") as f:
        assert json.load(f)["runs"] == 12
