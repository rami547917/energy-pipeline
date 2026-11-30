# Energy Pipeline

Hourly electricity consumption (Provence-Alpes-Côte d'Azur) and weather (Marseille) cleaning and integration pipeline.

## Setup

```bash
uv sync
```

## Configuration

Project settings are stored in `config.toml` (`data_dir`, `region_code`, `latitude`, `longitude`). Set the `DATA_DIR` environment variable to override `paths.data_dir`.

## Quality & Tests

```bash
uv run ruff check
uv run pytest
```
