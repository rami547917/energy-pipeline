import datetime as dt

import pandas as pd
import pytest

from energy_pipeline.features import build_daily_features, make_target, time_split


def synthetic_daily(days: int = 30) -> pd.DataFrame:
    dates = pd.date_range("2025-01-01", periods=days, freq="1D").date
    return pd.DataFrame(
        {
            "date": dates,
            "mean_mw": [3000.0 + 10.0 * i for i in range(days)],
            "mean_temperature_c": [10.0 + 0.1 * i for i in range(days)],
        }
    )


def test_build_daily_features_lags():
    daily = synthetic_daily(30)
    feat = build_daily_features(daily)
    first = feat.iloc[0]
    assert first["date"] == dt.date(2025, 1, 8)
    assert first["mean_mw_lag1"] == pytest.approx(3060.0)  # Jan 7 value
    assert first["mean_mw_lag7"] == pytest.approx(3000.0)  # Jan 1 value


def test_time_split_keeps_chronological_order():
    feat = build_daily_features(synthetic_daily(30))
    train, test = time_split(feat, test_days=5)
    assert len(test) == 5
    assert train["date"].max() < test["date"].min()


def test_make_target_raises_when_test_has_single_class():
    feat = build_daily_features(synthetic_daily(30))
    # Monotonic rise puts all last 5 days above the train 85th percentile
    train, test = time_split(feat, test_days=5)
    with pytest.raises(ValueError, match="only one class"):
        make_target(train, test)
