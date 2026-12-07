# Energy Pipeline

![tests](https://github.com/rami547917/energy-pipeline/actions/workflows/tests.yml/badge.svg)

Hourly electricity consumption (Provence-Alpes-CÃ´te d'Azur) and weather (Marseille) cleaning and integration pipeline.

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

Run from the live ODRÃ‰ and Open-Meteo APIs:

```bash
uv run python -m energy_pipeline.pipeline --source api --days 10
```

The pipeline is idempotent: it can be re-run safely without duplicating existing rows.

## Quality & Tests

```bash
uv run ruff check
uv run pytest
```


