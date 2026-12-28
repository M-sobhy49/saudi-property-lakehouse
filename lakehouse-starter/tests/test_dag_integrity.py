"""The DAG file must import without errors. Skipped when Airflow isn't installed."""

from pathlib import Path

import pytest

pytest.importorskip("airflow.sdk")

DAG_DIR = Path(__file__).resolve().parents[1] / "airflow" / "dags"


def test_dags_import_cleanly():
    from airflow.models import DagBag

    bag = DagBag(dag_folder=str(DAG_DIR))
    assert not bag.import_errors, bag.import_errors
    assert "saudi_property_pipeline" in bag.dags
