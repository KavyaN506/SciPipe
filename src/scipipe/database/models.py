
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
)


class Base(DeclarativeBase):
    """Base class for all SciPipe database models."""


class PipelineRun(Base):
    """Store metadata for an individual pipeline execution."""

    __tablename__ = "pipeline_runs"

    run_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    completed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    duration_seconds: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    config_path: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    input_format: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    input_path: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    input_rows: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    input_columns: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    output_rows: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    output_columns: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    processed_dataset_path: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    validation_report_path: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    statistics_report_path: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    processing_metadata: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
    )

    validation: Mapped["ValidationResult"] = relationship(
        back_populates="pipeline_run",
        cascade="all, delete-orphan",
        uselist=False,
    )

    column_statistics: Mapped[list["ColumnStatistic"]] = relationship(
        back_populates="pipeline_run",
        cascade="all, delete-orphan",
    )


class ValidationResult(Base):
    """Store validation results for a pipeline execution."""

    __tablename__ = "validation_results"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    run_id: Mapped[str] = mapped_column(
        ForeignKey("pipeline_runs.run_id"),
        unique=True,
        nullable=False,
    )

    is_valid: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    error_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    errors: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
    )

    pipeline_run: Mapped["PipelineRun"] = relationship(
        back_populates="validation",
    )


class ColumnStatistic(Base):
    """Store descriptive statistics for individual data columns."""

    __tablename__ = "column_statistics"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    run_id: Mapped[str] = mapped_column(
        ForeignKey("pipeline_runs.run_id"),
        nullable=False,
    )

    column_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    mean: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    std: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    min_value: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    max_value: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    pipeline_run: Mapped["PipelineRun"] = relationship(
        back_populates="column_statistics",
    )

    __table_args__ = (
        UniqueConstraint(
            "run_id",
            "column_name",
            name="uq_run_column_statistic",
        ),
    )
