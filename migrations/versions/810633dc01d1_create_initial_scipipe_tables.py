
"""Create initial SciPipe tables.

Revision ID: 810633dc01d1
Revises:
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "810633dc01d1"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create all SciPipe database tables."""

    op.create_table(
        "pipeline_runs",
        sa.Column("run_id", sa.String(length=36), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("duration_seconds", sa.Float(), nullable=False),
        sa.Column("config_path", sa.Text(), nullable=False),
        sa.Column("input_format", sa.String(length=20), nullable=False),
        sa.Column("input_path", sa.Text(), nullable=False),
        sa.Column("input_rows", sa.Integer(), nullable=False),
        sa.Column("input_columns", sa.Integer(), nullable=False),
        sa.Column("output_rows", sa.Integer(), nullable=False),
        sa.Column("output_columns", sa.Integer(), nullable=False),
        sa.Column("processed_dataset_path", sa.Text(), nullable=False),
        sa.Column("validation_report_path", sa.Text(), nullable=False),
        sa.Column("statistics_report_path", sa.Text(), nullable=False),
        sa.Column("processing_metadata", sa.JSON(), nullable=False),
        sa.PrimaryKeyConstraint("run_id"),
    )

    op.create_table(
        "validation_results",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("run_id", sa.String(length=36), nullable=False),
        sa.Column("is_valid", sa.Boolean(), nullable=False),
        sa.Column("error_count", sa.Integer(), nullable=False),
        sa.Column("errors", sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(
            ["run_id"],
            ["pipeline_runs.run_id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("run_id"),
    )

    op.create_table(
        "column_statistics",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("run_id", sa.String(length=36), nullable=False),
        sa.Column("column_name", sa.String(length=255), nullable=False),
        sa.Column("count", sa.Integer(), nullable=False),
        sa.Column("mean", sa.Float(), nullable=True),
        sa.Column("std", sa.Float(), nullable=True),
        sa.Column("min_value", sa.Float(), nullable=True),
        sa.Column("max_value", sa.Float(), nullable=True),
        sa.ForeignKeyConstraint(
            ["run_id"],
            ["pipeline_runs.run_id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "run_id",
            "column_name",
            name="uq_run_column_statistic",
        ),
    )


def downgrade() -> None:
    """Drop SciPipe tables in dependency-safe order."""

    op.drop_table("column_statistics")
    op.drop_table("validation_results")
    op.drop_table("pipeline_runs")
