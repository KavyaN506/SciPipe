import json

from scipipe.reporting.json_report import write_validation_report


def test_write_validation_report(tmp_path):
    metadata = {
        "source": "sample.csv",
        "format": "csv",
        "row_count": 5,
        "column_count": 4,
        "sha256": "abc123",
    }

    validation = {
        "valid": True,
        "row_count": 5,
        "column_count": 4,
        "errors": [],
        "warnings": [],
    }

    output_path = tmp_path / "reports" / "report.json"

    saved_path = write_validation_report(
        metadata,
        validation,
        output_path,
    )

    assert saved_path.exists()

    report = json.loads(
        saved_path.read_text(encoding="utf-8")
    )

    assert report["dataset"]["row_count"] == 5
    assert report["validation"]["valid"] is True
    assert report["generated_at_utc"]
