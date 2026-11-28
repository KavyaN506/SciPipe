
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from scipipe.database.models import (
    ColumnStatistic,
    PipelineRun,
    ValidationResult,
)


def parse_timestamp(value: str | datetime) -> datetime:
    """Convert an ISO 8601 timestamp into a datetime object."""

    if isinstance(value, datetime):
        return value

    if not isinstance(value, str):
        raise TypeError(
            "Timestamp must be a datetime object or ISO 8601 string"
        )

    return datetime.fromisoformat(value)


def save_pipeline_run(
    session: Session,
    execution_metadata: dict,
    summary_statistics: dict,
    validation_errors: list | None = None,
) -> PipelineRun:
    """Persist pipeline execution metadata and scientific statistics."""

    input_metadata = execution_metadata["input"]
    output_metadata = execution_metadata["output"]
    validation_metadata = execution_metadata["validation"]

    pipeline_run = PipelineRun(
        run_id=execution_metadata["run_id"],
        status=execution_metadata["status"],
        started_at=parse_timestamp(
            execution_metadata["started_at_utc"]
        ),
        completed_at=parse_timestamp(
            execution_metadata["completed_at_utc"]
        ),
        duration_seconds=execution_metadata["duration_seconds"],
        config_path=execution_metadata["config_path"],
        input_format=input_metadata["format"],
        input_path=input_metadata["path"],
        input_rows=input_metadata["rows"],
        input_columns=input_metadata["columns"],
        output_rows=output_metadata["rows"],
        output_columns=output_metadata["columns"],
        processed_dataset_path=output_metadata["processed_dataset"],
        validation_report_path=output_metadata["validation_report"],
        statistics_report_path=output_metadata["statistics_report"],
        processing_metadata=execution_metadata["processing"],
    )

    pipeline_run.validation = ValidationResult(
        is_valid=validation_metadata["valid"],
        error_count=validation_metadata["error_count"],
        errors=validation_errors or [],
    )

    for column_name, statistics in summary_statistics.items():
        pipeline_run.column_statistics.append(
            ColumnStatistic(
                column_name=column_name,
                count=statistics["count"],
                mean=statistics["mean"],
                std=statistics["std"],
                min_value=statistics["min"],
                max_value=statistics["max"],
            )
        )

    try:
        session.add(pipeline_run)
        session.commit()
        session.refresh(pipeline_run)

    except Exception:
        session.rollback()
        raise

    return pipeline_run


def get_pipeline_run(
    session: Session,
    run_id: str,
) -> PipelineRun | None:
    """Retrieve one pipeline execution and its related records."""

    statement = (
        select(PipelineRun)
        .options(
            selectinload(PipelineRun.validation),
            selectinload(PipelineRun.column_statistics),
        )
        .where(PipelineRun.run_id == run_id)
    )

    return session.scalars(statement).first()


def list_pipeline_runs(
    session: Session,
    limit: int = 20,
) -> list[PipelineRun]:
    """Retrieve recent pipeline executions."""

    if limit < 1:
        raise ValueError("limit must be greater than zero")

    statement = (
        select(PipelineRun)
        .order_by(PipelineRun.started_at.desc())
        .limit(limit)
    )

    return list(session.scalars(statement).all())

