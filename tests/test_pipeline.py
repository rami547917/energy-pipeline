import shutil
import sys
from pathlib import Path

import pandas as pd
import pytest
import requests

from energy_pipeline import pipeline

FROZEN = Path(__file__).resolve().parents[1] / "data" / "frozen"


@pytest.fixture
def no_internet(monkeypatch):
    def refuse(*args, **kwargs):
        raise requests.ConnectionError("no internet in this test")

    monkeypatch.setattr(requests, "get", refuse)


def data_dir_with_frozen_copy(folder: Path) -> Path:
    shutil.copytree(FROZEN, folder / "frozen")
    return folder


def test_pipeline_frozen_runs_offline(tmp_path, no_internet):
    output = pipeline.run("frozen", data_dir_with_frozen_copy(tmp_path))
    table = pd.read_parquet(output)
    assert len(table) > 10_000
    assert table["consumption_mw"].notna().all()


def test_pipeline_is_idempotent(tmp_path, no_internet):
    data_dir = data_dir_with_frozen_copy(tmp_path)
    first = pd.read_parquet(pipeline.run("frozen", data_dir))
    second = pd.read_parquet(pipeline.run("frozen", data_dir))
    assert len(second) == len(first)
    assert second["timestamp"].is_unique


def test_pipeline_works_in_path_with_spaces_and_accents(tmp_path, no_internet):
    custom_dir = tmp_path / "Mes données 2026"
    custom_dir.mkdir()
    output = pipeline.run("frozen", data_dir_with_frozen_copy(custom_dir))
    table = pd.read_parquet(output)
    assert len(table) > 10_000


def test_pipeline_exits_on_invalid_consumption(tmp_path, monkeypatch):
    data_dir = data_dir_with_frozen_copy(tmp_path)
    csv_path = data_dir / "frozen" / "consumption_paca.csv"
    df = pd.read_csv(csv_path, sep=";")
    df.loc[0, "consommation"] = -40
    df.to_csv(csv_path, sep=";", index=False)

    monkeypatch.setenv("DATA_DIR", str(data_dir))
    monkeypatch.setattr(sys, "argv", ["pipeline", "--source", "frozen"])
    with pytest.raises(SystemExit) as exc:
        pipeline.main()
    assert exc.value.code == 1
    assert not (data_dir / "processed" / pipeline.OUTPUT_NAME).exists()
