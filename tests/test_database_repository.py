
import pytest

from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker

from scipipe.database.models import (
    Base,
    ColumnStatistic,
    PipelineRun,
)
from scipipe.database.repository import (
    get_pipeline_run,
    list_pipeline_runs,
    save_pipeline_run,
)


@pytest.fixture
def session():
    """Create an isolated in-memory SQLite database."""

    engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(engine)

    SessionLocal = sessionmaker(
        bind=engine,
        expire_on_commit=False,
    )

    with SessionLocal() as database_session:
        yield database_session

    engine.dispose()


@pytest.fixture
def sample_execution_metadata():
    return {
        "run_id": "test-run-001",
        "status": "success",
        "started_at_utc": "2026-11-28T10:00:00+00:00",
        "completed_at_utc": "2026-11-28T10:00:05+00:00",
        "duration_seconds": 5.0,
        "config_path": "/project/configs/pipeline.yaml",
        "input": {
            "format": "csv",
            "path": "/project/data/sample.csv",
            "rows": 100,
            "columns": 3,
        },
        "processing": {
            "operations_applied": 1,
        },
        "validation": {
            "valid": True,
            "error_count": 0,
        },
        "output": {
            "rows": 100,
            "columns": 4,
            "processed_dataset": "/project/data/processed.csv",
            "validation_report": "/project/reports/validation.json",
            "statistics_report": "/project/reports/statistics.json",
        },
    }


@pytest.fixture
def sample_statistics():
    return {
        "energy": {
            "count": 100,
            "mean": 45.5,
            "std": 12.3,
            "min": 10.0,
            "max": 90.0,
        },
        "momentum": {
            "count": 100,
            "mean": 25.0,
            "std": 5.5,
            "min": 5.0,
            "max": 50.0,
        },
    }


def test_save_pipeline_run(
    session,
    sample_execution_metadata,
    sample_statistics,
):
    run = save_pipeline_run(
        session,
        sample_execution_metadata,
        sample_statistics,
    )

    assert run.run_id == "test-run-001"
    assert run.status == "success"
    assert run.input_format == "csv"
    assert run.input_rows == 100
    assert run.output_rows == 100


def test_save_validation_result(
    session,
    sample_execution_metadata,
    sample_statistics,
):
    run = save_pipeline_run(
        session,
        sample_execution_metadata,
        sample_statistics,
        validation_errors=[],
    )

    retrieved = get_pipeline_run(
        session,
        run.run_id,
    )

    assert retrieved.validation.is_valid is True
    assert retrieved.validation.error_count == 0
    assert retrieved.validation.errors == []


def test_save_column_statistics(
    session,
    sample_execution_metadata,
    sample_statistics,
):
    run = save_pipeline_run(
        session,
        sample_execution_metadata,
        sample_statistics,
    )

    statement = select(ColumnStatistic).where(
        ColumnStatistic.run_id == run.run_id
    )

    statistics = list(session.scalars(statement).all())

    assert len(statistics) == 2

    energy = next(
        item for item in statistics
        if item.column_name == "energy"
    )

    assert energy.count == 100
    assert energy.mean == 45.5
    assert energy.std == 12.3
    assert energy.min_value == 10.0
    assert energy.max_value == 90.0


def test_get_nonexistent_pipeline_run(session):
    result = get_pipeline_run(
        session,
        "does-not-exist",
    )

    assert result is None


def test_list_pipeline_runs(
    session,
    sample_execution_metadata,
    sample_statistics,
):
    save_pipeline_run(
        session,
        sample_execution_metadata,
        sample_statistics,
    )

    runs = list_pipeline_runs(session)

    assert len(runs) == 1
    assert runs[0].run_id == "test-run-001"


def test_list_pipeline_runs_rejects_invalid_limit(session):
    with pytest.raises(ValueError):
        list_pipeline_runs(session, limit=0)


def test_pipeline_run_persists_processing_metadata(
    session,
    sample_execution_metadata,
    sample_statistics,
):
    run = save_pipeline_run(
        session,
        sample_execution_metadata,
        sample_statistics,
    )

    assert run.processing_metadata == {
        "operations_applied": 1,
    }


def test_pipeline_run_saves_all_statistics(
    session,
    sample_execution_metadata,
    sample_statistics,
):
    run = save_pipeline_run(
        session,
        sample_execution_metadata,
        sample_statistics,
    )

    statement = select(
        func.count(ColumnStatistic.id)
    ).where(
        ColumnStatistic.run_id == run.run_id
    )

    assert session.scalar(statement) == 2
