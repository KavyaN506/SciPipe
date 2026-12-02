
import json
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import os

from dotenv import load_dotenv

from scipipe.database.database import (
    create_database_engine,
    create_database_tables,
    create_session_factory,
)
from scipipe.database.repository import save_pipeline_run
import awkward as ak
import pandas as pd

from scipipe.analysis.statistics import (
    calculate_summary_statistics,
)
from scipipe.analysis.visualization import generate_analysis_plots
from scipipe.reporting.analysis_report import write_analysis_report
from scipipe.config import load_config
from scipipe.ingestion.csv_reader import read_csv_dataset
from scipipe.ingestion.root_reader import read_root_dataset
from scipipe.logging_config import setup_logging
from scipipe.processing.transforms import apply_transformations
from scipipe.reporting.json_report import write_validation_report
from scipipe.reporting.run_metadata import write_run_metadata
from scipipe.validation.schema import validate_dataframe
import logging

logger = logging.getLogger("scipipe.pipeline")

def _root_arrays_to_dataframe(
    arrays: ak.Array,
) -> pd.DataFrame:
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


def run_pipeline(
    config_path: str | Path,
) -> dict[str, Any]:
    """Run ingestion, validation, processing, and reporting."""
    load_dotenv()

    logger.info(
        "Initializing pipeline with configuration: %s",
        config_path,
    )

    config = load_config(config_path)

    logger.info("Pipeline configuration loaded successfully.")

    run_id = str(uuid.uuid4())
    start_time = datetime.now(timezone.utc)
    start_counter = time.perf_counter()

    # Configure logging.
    logging_config = config.get("logging", {})

    setup_logging(
        level=logging_config.get("level", "INFO"),
        log_file=logging_config.get("file"),
    )

    # Load configuration sections.
    pipeline_config = config.get("pipeline", {})
    validation_config = config.get("validation", {})
    processing_config = config.get("processing", {})
    reporting_config = config.get("reporting", {})
    database_config = config.get("database", {})
    # Determine input format and path.
    input_format = pipeline_config.get(
        "input_format",
        "csv",
    ).lower()

    input_path = pipeline_config.get("input_path")

    if not input_path:
        raise ValueError(
            "Pipeline input_path is not configured"
        )

    # --------------------------------------------------
    # 1. DATA INGESTION
    # --------------------------------------------------
    logger.info(
         "Starting data ingestion. Format: %s | Input: %s",
         input_format,
         input_path,
    )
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
    logger.info(
        "Data ingestion completed. Rows: %d | Columns: %d",
        len(dataframe),
        len(dataframe.columns),
    )
    # --------------------------------------------------
    # 2. DATA VALIDATION
    # --------------------------------------------------

    validation_report = validate_dataframe(
        dataframe,
        required_columns=validation_config.get(
            "required_columns",
            [],
        ),
        numeric_columns=validation_config.get(
            "numeric_columns",
            [],
        ),
        unique_columns=validation_config.get(
            "unique_columns",
            [],
        ),
        minimum_values=validation_config.get(
            "minimum_values",
            {},
        ),
        maximum_values=validation_config.get(
            "maximum_values",
            {},
        ),
        range_values=validation_config.get(
            "range_values",
            {},
        ),
        outlier_columns=validation_config.get(
            "outlier_columns",
            [],
        ),
        iqr_multiplier=validation_config.get(
            "iqr_multiplier",
            1.5,
        ),
        allow_missing_values=validation_config.get(
            "allow_missing_values",
            False,
        ),
    )
    logger.info(
         "Data validation completed. Valid: %s | Errors: %d",
         validation_report["valid"],
         len(validation_report["errors"]),
    )
    report_path = reporting_config.get(
        "validation_report",
        "reports/validation_report.json",
    )

    # Reject invalid datasets when configured to do so.
    if (
        not validation_report["valid"]
        and validation_config.get(
            "reject_invalid_records",
            False,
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

    # --------------------------------------------------
    # 3. DATA TRANSFORMATIONS AND FILTERING
    # --------------------------------------------------
    logger.info("Starting data transformations and filtering.")
    processed_dataframe, processing_metadata = (
        apply_transformations(
            dataframe,
            processing_config,
        )
    )
    logger.info(
         "Transformations completed. Output rows: %d | Columns: %d",
         len(processed_dataframe),
         len(processed_dataframe.columns),
    )
    # --------------------------------------------------
    # 4. SAVE PROCESSED DATASET
    # --------------------------------------------------

    output_directory = Path(
        pipeline_config.get(
            "output_path",
            "data/processed",
        )
    )

    output_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    processed_file = output_directory / "processed.csv"

    processed_dataframe.to_csv(
        processed_file,
        index=False,
    )

    output_path = str(processed_file.resolve())
    logger.info(
        "Processed dataset saved: %s",
        output_path,
    )
    # --------------------------------------------------
    # 5. CALCULATE SUMMARY STATISTICS
    # --------------------------------------------------

    summary_statistics = calculate_summary_statistics(
        processed_dataframe
    )
    logger.info(
        "Summary statistics calculated for %d columns.",
        len(summary_statistics),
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

    with statistics_file.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            summary_statistics,
            file,
            indent=4,
            allow_nan=False,
        )

    statistics_path = str(statistics_file.resolve())
    # --------------------------------------------------
    # 5B. SCIENTIFIC VISUALIZATION AND ANALYSIS REPORT
    # --------------------------------------------------

    visualization_config = reporting_config.get(
        "visualization",
        {},
    )

    visualization_result = {
        "enabled": False,
        "histograms": {},
        "correlation_heatmap": None,
        "correlation_columns": [],
        "skipped_columns": [],
    }

    analysis_report_path = None

    if visualization_config.get("enabled", False):
        logger.info(
            "Starting scientific visualization."
        )

        visualization_result = {
            "enabled": True,
            **generate_analysis_plots(
                processed_dataframe,
                output_directory=visualization_config.get(
                    "output_directory",
                    "reports/figures",
                ),
                columns=visualization_config.get("columns"),
                bins=visualization_config.get("bins", 30),
            ),
        }

        analysis_report_path = write_analysis_report(
            summary_statistics=summary_statistics,
            visualization=visualization_result,
            output_path=reporting_config.get(
                "analysis_report",
                "reports/analysis_report.json",
            ),
            dataset={
                "rows": len(processed_dataframe),
                "columns": list(
                    processed_dataframe.columns
                ),
                "input_format": input_format,
            },
        )

        logger.info(
            "Scientific visualization completed. "
            "Analysis report: %s",
            analysis_report_path,
        )
    # --------------------------------------------------
    # 6. SAVE VALIDATION REPORT
    # --------------------------------------------------

    metadata["processing"] = processing_metadata
    metadata["summary_statistics"] = summary_statistics
    metadata["statistics_path"] = statistics_path
    metadata["visualization"] = visualization_result
    metadata["analysis_report_path"] = (
       str(analysis_report_path)
       if analysis_report_path
       else None
    )
    metadata["output"] = output_path

    saved_report = write_validation_report(
        metadata,
        validation_report,
        report_path,
    )

    # --------------------------------------------------
    # 7. RECORD EXECUTION METADATA
    # --------------------------------------------------

    end_time = datetime.now(timezone.utc)

    duration_seconds = (
        time.perf_counter() - start_counter
    )

    execution_metadata = {
        "run_id": run_id,
        "status": "success",
        "started_at_utc": start_time.isoformat(),
        "completed_at_utc": end_time.isoformat(),
        "duration_seconds": round(
            duration_seconds,
            6,
        ),
        "config_path": str(
            Path(config_path).resolve()
        ),
        "input": {
            "format": input_format,
            "path": str(
                Path(input_path).resolve()
            ),
            "rows": len(dataframe),
            "columns": len(dataframe.columns),
        },
        "processing": processing_metadata,
        "validation": {
            "valid": validation_report["valid"],
            "error_count": len(
                validation_report["errors"]
            ),
        },
        "output": {
            "rows": len(processed_dataframe),
            "columns": len(processed_dataframe.columns),
            "processed_dataset": output_path,
            "validation_report": str(
                saved_report.resolve()
            ),
            "statistics_report": statistics_path,
            "visualization": visualization_result,
            "analysis_report": (
                str(analysis_report_path)
                if analysis_report_path
                else None
            ),
        },
    }

    execution_metadata_path = reporting_config.get(
        "execution_metadata",
        "reports/run_metadata.json",
    )

    saved_execution_metadata = write_run_metadata(
        execution_metadata,
        execution_metadata_path,
    )
    logger.info(
       "Execution metadata saved: %s",
       saved_execution_metadata,
    )
    # --------------------------------------------------
    # 8. OPTIONAL DATABASE PERSISTENCE
    # --------------------------------------------------

    database_result = {
        "enabled": database_config.get("enabled", False),
        "saved": False,
    }
    if database_config.get("enabled", False):
       logger.info("Starting PostgreSQL persistence.")
    if database_config.get("enabled", False):
        database_url_env = database_config.get(
            "url_env",
            "DATABASE_URL",
        )

        database_url = os.getenv(database_url_env)

        if not database_url:
            raise ValueError(
                f"Database is enabled, but environment variable "
                f"'{database_url_env}' is not configured"
            )

        engine = create_database_engine(database_url)

        try:
            if database_config.get("create_tables", True):
                create_database_tables(engine)

            session_factory = create_session_factory(engine)

            with session_factory() as session:
                save_pipeline_run(
                    session=session,
                    execution_metadata=execution_metadata,
                    summary_statistics=summary_statistics,
                    validation_errors=validation_report["errors"],
                )

            database_result["saved"] = True
            logger.info(
                "Pipeline run successfully saved to PostgreSQL. Run ID: %s",
                run_id,
            )
            database_result["run_id"] = run_id

        finally:
            engine.dispose()

    # --------------------------------------------------
    # 8. RETURN PIPELINE RESULTS
    # --------------------------------------------------
    logger.info(
        "Pipeline completed successfully. Run ID: %s | Duration: %.3f seconds",
        run_id,
        duration_seconds,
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
        "visualization": visualization_result,
        "analysis_report": (
            str(analysis_report_path)
            if analysis_report_path
            else None
        ),
        "analysis_report_path": (
            str(analysis_report_path)
            if analysis_report_path
            else None
        ),
        "execution_metadata": execution_metadata,
        "execution_metadata_path": str(
            saved_execution_metadata.resolve()
        ),
        "database": database_result,
    }

