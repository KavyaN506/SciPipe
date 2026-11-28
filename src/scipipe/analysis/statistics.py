from typing import Any

import pandas as pd


def calculate_summary_statistics(
    dataframe: pd.DataFrame,
) -> dict[str, dict[str, Any]]:
    """Calculate descriptive statistics for numeric columns."""

    numeric_columns = list(
        dataframe.select_dtypes(include="number").columns
    )

    # Preserve entirely empty columns so their zero-count
    # statistics can be reported.
    for column in dataframe.columns:
        if dataframe[column].isna().all():
            if column not in numeric_columns:
                numeric_columns.append(column)

    statistics = {}

    for column in numeric_columns:
        values = pd.to_numeric(
            dataframe[column],
            errors="coerce",
        ).dropna()

        statistics[column] = {
            "count": int(values.count()),
            "mean": (
                float(values.mean())
                if not values.empty
                else None
            ),
            "std": (
                float(values.std())
                if len(values) > 1
                else None
            ),
            "min": (
                float(values.min())
                if not values.empty
                else None
            ),
            "max": (
                float(values.max())
                if not values.empty
                else None
            ),
        }

    return statistics
