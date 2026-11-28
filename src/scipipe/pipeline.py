import json

from scipipe.analysis.statistics import (
    calculate_summary_statistics,
)
from pathlib import Path
from typing import Any

import awkward as ak
import pandas as pd

from scipipe.config import load_config
from scipipe.ingestion.csv_reader import read_csv_dataset
from scipipe.ingestion.root_reader import read_root_dataset
from scipipe.logging_config import setup_logging
from scipipe.processing.transforms import apply_transformations
from scipipe.reporting.json_report import write_validation_report
from scipipe.validation.schema import validate_dataframe


def _root_arrays_to_dataframe(arrays: ak.Array) -> pd.DataFrame:
    """Convert scalar ROOT branches to a DataFrame for validation."""
    dataframe_columns = {}

    for branch in arrays.fields:
        try:
            values = ak.to_numpy(arrays[branch])
        except (ValueError, TypeError) as error:
            raise ValueError(
                f"ROOT branch '{branch}' contains jagged or "
                "non-scalar data. The pipeline currently validates "
                "scalar branches only; use read_root_dataset() "
                "directly to preserve Awkward Array data."
            ) from error

        if values.ndim != 1:
            raise ValueError(
                f"ROOT branch '{branch}' is not a one-dimensional "
                "scalar branch."
            )

        dataframe_columns[branch] = values

    return pd.DataFrame(dataframe_columns)


def run_pipeline(config_path: str | Path) -> dict[str, Any]:
    """Run ingestion, validation, processing, and reporting."""
    config = load_config(config_path)

    logging_config = config.get("logging", {})
    setup_logging(
        level=logging_config.get("level", "INFO"),
        log_file=logging_config.get("file"),
    )

    pipeline_config = config.get("pipeline", {})
    validation_config = config.get("validation", {})
    processing_config = config.get("processing", {})
    reporting_config = config.get("reporting", {})

    input_format = pipeline_config.get(
        "input_format", "csv"
    ).lower()
    input_path = pipeline_config.get("input_path")

    if not input_path:
        raise ValueError("Pipeline input_path is not configured")

    if input_format == "csv":
        dataframe, metadata = read_csv_dataset(input_path)

    elif input_format == "root":
        tree_name = pipeline_config.get("tree_name")

        if not tree_name:
            raise ValueError(
                "Pipeline tree_name is required for ROOT input"
            )

        branches = pipeline_config.get("branches") or None

        root_arrays, metadata = read_root_dataset(
            input_path,
            tree_name=tree_name,
            branches=branches,
        )

        dataframe = _root_arrays_to_dataframe(root_arrays)

    else:
        raise ValueError(
            f"Unsupported input format: {input_format}"
        )

    # Validate the original dataset before filtering.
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

    if (
        not validation_report["valid"]
        and validation_config.get(
            "reject_invalid_records", False
        )
    ):
        saved_report = write_validation_report(
            metadata,
            validation_report,
            report_path,
        )

        raise ValueError(
            "Dataset validation failed: "
            f"{validation_report['errors']}. "
            f"Report saved to: {saved_report}"
        )

    # Apply transformations and filters after validation.
    processed_dataframe, processing_metadata = (
        apply_transformations(
            dataframe,
            processing_config,
        )
    )
        # Save the processed dataset.
    output_directory = Path(
        pipeline_config.get("output_path", "data/processed")
    )
    output_directory.mkdir(parents=True, exist_ok=True)

    processed_file = output_directory / "processed.csv"

    processed_dataframe.to_csv(
        processed_file,
        index=False,
    )

    output_path = str(processed_file.resolve())
        # Calculate statistics from the processed dataset.
    summary_statistics = calculate_summary_statistics(
        processed_dataframe
    )

    statistics_path = reporting_config.get(
        "summary_statistics",
        "reports/summary_statistics.json",
    )

    statistics_file = Path(statistics_path)
    statistics_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with statistics_file.open("w", encoding="utf-8") as file:
        json.dump(
            summary_statistics,
            file,
            indent=4,
            allow_nan=False,
        )

    statistics_path = str(statistics_file.resolve())
    metadata["processing"] = processing_metadata
    metadata["summary_statistics"] = summary_statistics
    metadata["statistics_path"] = statistics_path
    metadata["output"] = output_path
    saved_report = write_validation_report(
        metadata,
        validation_report,
        report_path,
    )

    return {
        "dataframe": processed_dataframe,
        "metadata": metadata,
        "validation": validation_report,
        "processing": processing_metadata,
        "report_path": str(saved_report.resolve()),
        "output_path": output_path,
        "summary_statistics": summary_statistics,
        "statistics_path": statistics_path,
    }

