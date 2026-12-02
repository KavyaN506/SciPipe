from pathlib import Path
import re
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def _safe_filename(column: str, index: int) -> str:
    """Create a filesystem-safe filename for a column."""
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", column)
    slug = slug.strip("_").lower() or "column"

    return f"{index:02d}_{slug}.png"


def generate_analysis_plots(
    dataframe: pd.DataFrame,
    output_directory: str | Path,
    columns: list[str] | None = None,
    bins: int = 30,
) -> dict[str, Any]:
    """
    Generate histograms and a correlation heatmap.

    Returns metadata containing generated figure paths,
    correlation columns, and skipped columns.
    """
    if bins < 1:
        raise ValueError("Histogram bins must be at least 1.")

    output_directory = Path(output_directory)
    output_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    selected_columns = (
        columns
        if columns is not None
        else list(dataframe.columns)
    )

    histograms = {}
    skipped_columns = []
    numeric_data = {}

    for index, column in enumerate(selected_columns):
        if column not in dataframe.columns:
            skipped_columns.append(column)
            continue

        values = pd.to_numeric(
            dataframe[column],
            errors="coerce",
        )

        values = values.replace(
            [np.inf, -np.inf],
            np.nan,
        ).dropna()

        if values.empty:
            skipped_columns.append(column)
            continue

        numeric_data[column] = values

        figure, axis = plt.subplots(figsize=(8, 5))

        try:
            axis.hist(
                values,
                bins=bins,
                edgecolor="black",
                alpha=0.8,
            )

            axis.set_title(f"Distribution of {column}")
            axis.set_xlabel(column)
            axis.set_ylabel("Frequency")
            axis.grid(
                axis="y",
                alpha=0.25,
            )

            figure.tight_layout()

            figure_path = (
                output_directory
                / _safe_filename(column, index)
            )

            figure.savefig(
                figure_path,
                dpi=150,
                bbox_inches="tight",
            )

            histograms[column] = str(
                figure_path.resolve()
            )

        finally:
            plt.close(figure)

    # Correlation requires at least two non-constant
    # numeric columns with sufficient observations.
    correlation_columns = [
        column
        for column, values in numeric_data.items()
        if len(values) >= 2 and values.nunique() > 1
    ]

    correlation_path = None

    if len(correlation_columns) >= 2:
        correlation_dataframe = pd.DataFrame(
            {
                column: numeric_data[column]
                for column in correlation_columns
            }
        )

        correlation_matrix = (
            correlation_dataframe.corr()
        )

        figure, axis = plt.subplots(
            figsize=(
                max(7, len(correlation_columns) * 1.1),
                max(6, len(correlation_columns) * 0.9),
            )
        )

        try:
            image = axis.imshow(
                correlation_matrix,
                cmap="coolwarm",
                vmin=-1,
                vmax=1,
            )

            axis.set_xticks(
                range(len(correlation_columns))
            )
            axis.set_yticks(
                range(len(correlation_columns))
            )

            axis.set_xticklabels(
                correlation_columns,
                rotation=45,
                ha="right",
            )
            axis.set_yticklabels(
                correlation_columns
            )

            axis.set_title("Feature Correlation Matrix")

            if len(correlation_columns) <= 12:
                for row in range(
                    len(correlation_columns)
                ):
                    for column in range(
                        len(correlation_columns)
                    ):
                        value = correlation_matrix.iloc[
                            row,
                            column,
                        ]

                        if pd.notna(value):
                            axis.text(
                                column,
                                row,
                                f"{value:.2f}",
                                ha="center",
                                va="center",
                                fontsize=9,
                            )

            figure.colorbar(
                image,
                ax=axis,
                label="Pearson correlation",
            )

            figure.tight_layout()

            correlation_file = (
                output_directory
                / "correlation_heatmap.png"
            )

            figure.savefig(
                correlation_file,
                dpi=150,
                bbox_inches="tight",
            )

            correlation_path = str(
                correlation_file.resolve()
            )

        finally:
            plt.close(figure)

    return {
        "histograms": histograms,
        "correlation_heatmap": correlation_path,
        "correlation_columns": correlation_columns,
        "skipped_columns": skipped_columns,
    }
