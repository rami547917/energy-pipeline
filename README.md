# Energy Pipeline

![tests](https://github.com/rami547917/energy-pipeline/actions/workflows/tests.yml/badge.svg)

Hourly electricity consumption (Provence-Alpes-Côte d'Azur) and weather (Marseille) cleaning and integration pipeline.

## Setup

```bash
uv sync
```

## Configuration

Project settings are stored in `config.toml` (`data_dir`, `region_code`, `latitude`, `longitude`). Set the `DATA_DIR` environment variable to override `paths.data_dir`.

## Pipeline

```text
ingest -> validate -> transform -> validate -> save
```

Run from the local frozen snapshot:

```bash
uv run python -m energy_pipeline.pipeline --source frozen
```

Run from the live ODRÉ and Open-Meteo APIs:

```bash
uv run python -m energy_pipeline.pipeline --source api --days 10
```

The pipeline is idempotent: it can be re-run safely without duplicating existing rows.

## Application

Start the Streamlit dashboard locally:

```bash
uv run streamlit run app/streamlit_app.py
```

Export the registered MLflow models into `models/` (when updating models locally):

```bash
uv run python -m energy_pipeline.export_models
```

## Quality & Tests

```bash
uv run ruff check
uv run pytest
```

## Automation

This repository uses two GitHub Actions workflows located in `.github/workflows/`:

- **Continuous Integration (`tests.yml`)**: Triggered automatically on every push and `pull_request`. It installs locked dependencies with `uv sync --locked` and runs `ruff check`, `ruff format --check`, and `pytest`.
- **Scheduled Data Refresh (`refresh.yml`)**: Triggered daily at 5:17 UTC via cron (`17 5 * * *`) and manually via `workflow_dispatch`. It fetches the last 10 days of consumption and weather data from the APIs, validates both raw and hourly tables with Pandera, and commits `data/processed/energy_hourly.parquet` as `github-actions[bot]` only when new rows are added.

### Where to View Results

- **Workflow runs and logs**: Open the **Actions** tab on GitHub and select either **tests** or **refresh data**.
- **Build status**: Check the **tests** badge at the top of this README.
- **Refreshed dataset commits**: Check the repository commit history on `main` for commits titled `Refresh data YYYY-MM-DD`.

## Monitoring

Data quality and distribution drift are checked after each refresh using `python -m energy_pipeline.monitoring --check` (`src/energy_pipeline/monitoring.py`):

- **Freshness**: Checks that the most recent hourly timestamp in `data/processed/energy_hourly.parquet` is at most **72 hours** old (`MAX_AGE_HOURS = 72`).
- **Completeness**: Checks that at most **2% of hours** (`MAX_MISSING_HOURS_SHARE = 0.02`, i.e., at most 14 missing hours out of 720) are missing over the last 30 days (`CURRENT_DAYS = 30`).
- **Drift**: Uses Evidently (`DataDriftPreset` with explicit Wasserstein distance `method="wasserstein"` and `DataSummaryPreset`) to compare the last 30 days against the same 30 calendar days one year earlier across `consumption_mw`, `temperature_c`, `wind_kmh`, `humidity_pct`, and `solar_mw`.
- **What a red run means**: Freshness or completeness failures exit with code `1` (`CHECK FAILED`), turning the GitHub Actions workflow **red** and triggering failure notifications while keeping the last valid dataset intact. Drift is logged in `reports/monitoring.json` and `reports/monitoring.html` (uploaded as a 14-day artifact) without blocking the pipeline, because real seasonal or weather shifts are expected year-over-year.
