import json
import yaml
import pytest
import pandas as pd
from scipipe.pipeline import run_pipeline
from sqlalchemy import select

from scipipe.database.models import (
    PipelineRun,
    ValidationResult,
    ColumnStatistic,
)

def create_config(tmp_path, csv_content, reject_invalid=False):
    csv_path = tmp_path / "dataset.csv"
    csv_path.write_text(csv_content)

    config = {
        "project": {
            "name": "SciPipe",
            "version": "0.1.0",
        },
        "pipeline": {
            "input_format": "csv",
            "input_path": str(csv_path),
            "output_path": str(tmp_path / "processed"),
        },
        "validation": {
            "reject_invalid_records": reject_invalid,
            "allow_missing_values": False,
            "required_columns": ["event_id", "energy_gev"],
            "numeric_columns": ["energy_gev"],
            "unique_columns": ["event_id"],
            "minimum_values": {"energy_gev": 0},
        },
        "logging": {
            "level": "INFO",
        },"reporting": {
    "validation_report": str(
        tmp_path / "reports" / "validation_report.json"
    ),
},
    }

    config_path = tmp_path / "pipeline.yaml"
    config_path.write_text(yaml.safe_dump(config))

    return config_path


def test_pipeline_reads_and_validates_dataset(tmp_path):
    config_path = create_config(
        tmp_path,
        "event_id,energy_gev\n1001,45.2\n1002,62.8\n",
    )

    result = run_pipeline(config_path)

    assert len(result["dataframe"]) == 2
    assert result["metadata"]["format"] == "csv"
    assert result["validation"]["valid"] is True
    assert result["validation"]["errors"] == []
    assert result["report_path"]
    assert result["report_path"].endswith(
    "validation_report.json"
    )

def test_pipeline_reports_invalid_dataset(tmp_path):
    config_path = create_config(
        tmp_path,
        "event_id,energy_gev\n1001,45.2\n1001,-5.0\n",
    )

    result = run_pipeline(config_path)

    assert result["validation"]["valid"] is False
    assert len(result["validation"]["errors"]) >= 2


def test_pipeline_can_reject_invalid_dataset(tmp_path):
    config_path = create_config(
        tmp_path,
        "event_id,energy_gev\n1001,-5.0\n",
        reject_invalid=True,
    )

    with pytest.raises(ValueError, match="Dataset validation failed"):
        run_pipeline(config_path)
def test_pipeline_applies_transformations_and_filters(tmp_path):
    config_path = create_config(
        tmp_path,
        "event_id,energy_gev\n"
        "1001,45.2\n"
        "1002,62.8\n"
        "1003,120.0\n",
    )

    config = yaml.safe_load(config_path.read_text())

    config["processing"] = {
        "add_columns": [
            {
                "name": "energy_mev",
                "source": "energy_gev",
                "operation": "multiply",
                "factor": 1000,
            }
        ],
        "filters": [
            {
                "column": "energy_gev",
                "minimum": 50,
            }
        ],
    }

    config_path.write_text(yaml.safe_dump(config))

    result = run_pipeline(config_path)

    dataframe = result["dataframe"]

    assert len(dataframe) == 2
    assert "energy_mev" in dataframe.columns
    assert dataframe["event_id"].tolist() == [1002, 1003]
    assert dataframe["energy_mev"].tolist() == [62800.0, 120000.0]

    assert result["processing"]["input_rows"] == 3
    assert result["processing"]["output_rows"] == 2
    assert result["processing"]["rows_removed"] == 1

def test_pipeline_saves_processed_csv(tmp_path):
    config_path = create_config(
        tmp_path,
        "event_id,energy_gev\n"
        "1001,45.2\n"
        "1002,62.8\n",
    )

    config = yaml.safe_load(config_path.read_text())

    config["processing"] = {
        "add_columns": [
            {
                "name": "energy_mev",
                "source": "energy_gev",
                "operation": "multiply",
                "factor": 1000,
            }
        ],
        "filters": [
            {
                "column": "energy_gev",
                "minimum": 50,
            }
        ],
    }

    config_path.write_text(yaml.safe_dump(config))

    result = run_pipeline(config_path)

    output_file = result["output_path"]

    assert output_file.endswith("processed.csv")

    saved_dataframe = pd.read_csv(output_file)

    assert len(saved_dataframe) == 1
    assert saved_dataframe["event_id"].tolist() == [1002]
    assert saved_dataframe["energy_mev"].tolist() == [62800.0]

def test_pipeline_saves_summary_statistics(tmp_path):
    config_path = create_config(
        tmp_path,
        "event_id,energy_gev\n"
        "1001,40.0\n"
        "1002,60.0\n"
        "1003,80.0\n",
    )

    config = yaml.safe_load(config_path.read_text())

    config["processing"] = {
        "filters": [
            {
                "column": "energy_gev",
                "minimum": 50,
            }
        ]
    }

    config_path.write_text(yaml.safe_dump(config))

    result = run_pipeline(config_path)

    statistics = result["summary_statistics"]

    assert statistics["energy_gev"]["count"] == 2
    assert statistics["energy_gev"]["mean"] == 70.0
    assert statistics["energy_gev"]["min"] == 60.0
    assert statistics["energy_gev"]["max"] == 80.0

    statistics_file = result["statistics_path"]

    assert statistics_file.endswith(
        "summary_statistics.json"
    )

    with open(statistics_file, encoding="utf-8") as file:
        saved_statistics = json.load(file)

    assert saved_statistics == statistics
def test_pipeline_saves_execution_metadata(tmp_path):
    config_path = create_config(
        tmp_path,
        "event_id,energy_gev\n"
        "1001,40.0\n"
        "1002,60.0\n"
        "1003,80.0\n",
    )

    config = yaml.safe_load(config_path.read_text())

    config["processing"] = {
        "filters": [
            {
                "column": "energy_gev",
                "minimum": 50,
            }
        ]
    }

    config_path.write_text(yaml.safe_dump(config))

    result = run_pipeline(config_path)

    metadata = result["execution_metadata"]

    assert metadata["status"] == "success"
    assert metadata["run_id"]
    assert metadata["input"]["rows"] == 3
    assert metadata["output"]["rows"] == 2
    assert metadata["validation"]["valid"] is True
    assert metadata["duration_seconds"] >= 0

    assert metadata["started_at_utc"].endswith("+00:00")
    assert metadata["completed_at_utc"].endswith("+00:00")

    metadata_file = result["execution_metadata_path"]

    assert metadata_file.endswith("run_metadata.json")

    with open(metadata_file, encoding="utf-8") as file:
        saved_metadata = json.load(file)

    assert saved_metadata == metadata
def test_pipeline_persists_run_to_database(
    tmp_path,
    monkeypatch,
):
    config_path = create_config(
        tmp_path,
        "event_id,energy_gev\n"
        "1001,40.0\n"
        "1002,60.0\n"
        "1003,80.0\n",
    )

    database_path = tmp_path / "scipipe_test.db"

    monkeypatch.setenv(
        "DATABASE_URL",
        f"sqlite:///{database_path}",
    )

    config = yaml.safe_load(config_path.read_text())

    config["database"] = {
        "enabled": True,
        "url_env": "DATABASE_URL",
        "create_tables": True,
    }

    config_path.write_text(yaml.safe_dump(config))

    result = run_pipeline(config_path)

    assert result["database"]["enabled"] is True
    assert result["database"]["saved"] is True
    assert result["database"]["run_id"] == (
        result["execution_metadata"]["run_id"]
    )

    from scipipe.database.database import (
        create_database_engine,
        create_session_factory,
    )

    engine = create_database_engine(
        f"sqlite:///{database_path}"
    )

    try:
        session_factory = create_session_factory(engine)

        with session_factory() as session:
            saved_run = session.get(
                PipelineRun,
                result["execution_metadata"]["run_id"],
            )

            assert saved_run is not None
            assert saved_run.status == "success"
            assert saved_run.input_rows == 3

            validation = session.scalars(
                select(ValidationResult).where(
                    ValidationResult.run_id
                    == saved_run.run_id
                )
            ).first()

            assert validation is not None
            assert validation.is_valid is True

            statistics = session.scalars(
                select(ColumnStatistic).where(
                    ColumnStatistic.run_id
                    == saved_run.run_id
                )
            ).all()

            assert len(statistics) >= 1

    finally:
        engine.dispose()
