from datetime import UTC, datetime

import pandas as pd

from energy_pipeline.monitoring import completeness, failed_checks, freshness


def hourly(start: str, hours: int) -> pd.DataFrame:
    return pd.DataFrame({"timestamp": pd.date_range(start, periods=hours, freq="1h", tz="UTC")})


def test_freshness_ok_when_recent() -> None:
    table = hourly("2026-01-01", 24)  # last row: 1 January, 23:00
    result = freshness(table, now=datetime(2026, 1, 2, 11, 0, tzinfo=UTC))
    assert result["age_hours"] == 12.0
    assert result["ok"]


def test_freshness_fails_when_nine_days_old() -> None:
    table = hourly("2026-01-01", 24)  # last row: 1 January, 23:00
    result = freshness(table, now=datetime(2026, 1, 10, 23, 0, tzinfo=UTC))
    assert result["age_hours"] == 216.0
    assert not result["ok"]


def test_completeness_reports_48_missing_hours_in_40_day_table() -> None:
    table = hourly("2026-01-01", 40 * 24)
    # Remove two full days (48 hours) near the end of the 40-day window
    gap_start = pd.Timestamp("2026-02-05 00:00:00+00:00")
    gap_end = pd.Timestamp("2026-02-06 23:00:00+00:00")
    gapped = table[(table["timestamp"] < gap_start) | (table["timestamp"] > gap_end)]

    result = completeness(gapped)
    assert result["expected_hours"] == 720
    assert result["missing_hours"] == 48
    assert not result["ok"]


def test_failed_checks_freshness_vs_drift() -> None:
    stale_summary = {
        "freshness": {"age_hours": 96.0, "ok": False},
        "completeness": {"missing_hours": 0, "ok": True},
        "drift": {"consumption_mw": {"score": 0.35, "threshold": 0.1, "drifted": True}},
    }
    problems = failed_checks(stale_summary)
    assert len(problems) == 1
    assert problems[0].startswith("data is stale:")

    drift_only_summary = {
        "freshness": {"age_hours": 6.0, "ok": True},
        "completeness": {"missing_hours": 0, "ok": True},
        "drift": {"consumption_mw": {"score": 0.35, "threshold": 0.1, "drifted": True}},
    }
    assert failed_checks(drift_only_summary) == []
