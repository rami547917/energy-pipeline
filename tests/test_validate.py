import pandas as pd
import pandera.errors
import pytest

from energy_pipeline.validate import validate_consumption, validate_hourly


def valid_hourly_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "timestamp": pd.to_datetime(["2025-01-01T00:00:00Z", "2025-01-01T01:00:00Z"], utc=True),
            "consumption_mw": [3500.0, 3400.0],
            "solar_mw": [0.0, 0.0],
            "wind_mw": [120.0, 130.0],
            "hydro_mw": [800.0, 750.0],
            "thermal_mw": [90.0, 95.0],
            "temperature_c": [8.5, 8.0],
            "wind_kmh": [15.0, 14.0],
            "humidity_pct": [70, 72],
        }
    )


def test_validate_consumption_rejects_bad_rows():
    raw = pd.DataFrame(
        {
            "date_heure": ["2025-01-01T00:00:00+00:00", "2025-01-01T00:30:00+00:00"],
            "nature": ["Données définitives", "Brouillon"],
            "consommation": [-40.0, 3500.0],
            "solaire": [None, None],
            "eolien": [None, None],
            "hydraulique": [None, None],
            "thermique": [None, None],
        }
    )
    with pytest.raises(pandera.errors.SchemaErrors) as exc_info:
        validate_consumption(raw)
    assert len(exc_info.value.failure_cases) == 2


def test_validate_hourly_accepts_valid_table():
    df = valid_hourly_df()
    validated = validate_hourly(df)
    assert len(validated) == 2


def test_validate_hourly_rejects_negative_consumption():
    df = valid_hourly_df()
    df.loc[0, "consumption_mw"] = -50.0
    with pytest.raises(pandera.errors.SchemaErrors):
        validate_hourly(df)
