
import numpy as np
import uproot
import yaml

from scipipe.pipeline import run_pipeline


def test_pipeline_reads_and_validates_root_dataset(tmp_path):
    # Create a small ROOT dataset for this test.
    root_path = tmp_path / "sample.root"

    with uproot.recreate(root_path) as root_file:
        root_file["Events"] = {
            "event_id": np.array([1001, 1002, 1003]),
            "energy_gev": np.array([45.2, 62.8, 38.4]),
        }

    # Configure SciPipe to use ROOT input.
    config = {
        "project": {
            "name": "SciPipe",
            "version": "0.1.0",
        },
        "pipeline": {
            "input_format": "root",
            "input_path": str(root_path),
            "tree_name": "Events",
            "branches": ["event_id", "energy_gev"],
        },
        "validation": {
            "reject_invalid_records": False,
            "allow_missing_values": False,
            "required_columns": ["event_id", "energy_gev"],
            "numeric_columns": ["energy_gev"],
            "unique_columns": ["event_id"],
            "minimum_values": {"energy_gev": 0},
        },
        "logging": {
            "level": "INFO",
        },
        "reporting": {
            "validation_report": str(
                tmp_path / "reports" / "root_validation.json"
            ),
        },
    }

    config_path = tmp_path / "pipeline.yaml"
    config_path.write_text(yaml.safe_dump(config))

    # Run the complete pipeline.
    result = run_pipeline(config_path)

    # Verify ingestion and validation.
    assert len(result["dataframe"]) == 3
    assert result["metadata"]["format"] == "root"
    assert result["metadata"]["tree_name"] == "Events"
    assert result["metadata"]["entry_count"] == 3
    assert result["validation"]["valid"] is True

    # Verify the persistent report was created.
    assert result["report_path"].endswith(
        "root_validation.json"
    )
    assert (tmp_path / "reports" / "root_validation.json").exists()
