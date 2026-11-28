import json

from scipipe.reporting.run_metadata import (
    write_run_metadata,
)


def test_writes_run_metadata(tmp_path):
    metadata = {
        "run_id": "test-run-001",
        "status": "success",
        "input_rows": 10,
        "processed_rows": 8,
    }

    output_path = tmp_path / "reports" / "run_metadata.json"

    saved_path = write_run_metadata(
        metadata,
        output_path,
    )

    assert saved_path.exists()

    with saved_path.open(encoding="utf-8") as file:
        saved_metadata = json.load(file)

    assert saved_metadata == metadata
