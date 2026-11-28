import yaml
import pytest

from scipipe.pipeline import run_pipeline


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
