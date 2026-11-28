from pathlib import Path
from typing import Any

from scipipe.config import load_config
from scipipe.ingestion.csv_reader import read_csv_dataset
from scipipe.logging_config import setup_logging
from scipipe.reporting.json_report import write_validation_report
from scipipe.validation.schema import validate_dataframe


def run_pipeline(config_path: str | Path) -> dict[str, Any]:
    """Run ingestion, validation, and report generation."""
    config = load_config(config_path)

    logging_config = config.get("logging", {})
    setup_logging(
        level=logging_config.get("level", "INFO"),
        log_file=logging_config.get("file"),
    )

    pipeline_config = config.get("pipeline", {})
    validation_config = config.get("validation", {})
    reporting_config = config.get("reporting", {})

    input_format = pipeline_config.get("input_format", "csv")
    input_path = pipeline_config.get("input_path")

    if not input_path:
        raise ValueError("Pipeline input_path is not configured")

    if input_format.lower() != "csv":
        raise ValueError(
            f"Unsupported input format: {input_format}"
        )

    dataframe, metadata = read_csv_dataset(input_path)

    validation_report = validate_dataframe(
        dataframe,
        required_columns=validation_config.get(
            "required_columns", []
        ),
        numeric_columns=validation_config.get(
            "numeric_columns", []
        ),
        unique_columns=validation_config.get(
            "unique_columns", []
        ),
        minimum_values=validation_config.get(
            "minimum_values", {}
        ),
        allow_missing_values=validation_config.get(
            "allow_missing_values", False
        ),
    )

    report_path = reporting_config.get(
        "validation_report",
        "reports/validation_report.json",
    )

    saved_report = write_validation_report(
        metadata,
        validation_report,
        report_path,
    )

    if (
        not validation_report["valid"]
        and validation_config.get(
            "reject_invalid_records", False
        )
    ):
        raise ValueError(
            "Dataset validation failed: "
            f"{validation_report['errors']}. "
            f"Report saved to: {saved_report}"
        )

    return {
        "dataframe": dataframe,
        "metadata": metadata,
        "validation": validation_report,
        "report_path": str(saved_report.resolve()),
    }
