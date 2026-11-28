from typing import Any

import pandas as pd


def validate_dataframe(
    dataframe: pd.DataFrame,
    required_columns: list[str] | None = None,
    numeric_columns: list[str] | None = None,
    unique_columns: list[str] | None = None,
    minimum_values: dict[str, float] | None = None,
    allow_missing_values: bool = False,
) -> dict[str, Any]:
    """
    Validate a DataFrame against basic scientific data rules.

    The function reports validation errors without modifying
    the original DataFrame.
    """
    errors = []
    warnings = []

    required_columns = required_columns or []
    numeric_columns = numeric_columns or []
    unique_columns = unique_columns or []
    minimum_values = minimum_values or {}

    # 1. Check required columns
    missing_columns = [
        column
        for column in required_columns
        if column not in dataframe.columns
    ]

    if missing_columns:
        errors.append(
            f"Missing required columns: {missing_columns}"
        )

    # 2. Check missing values
    if not allow_missing_values:
        missing_counts = dataframe.isnull().sum()
        columns_with_missing = missing_counts[
            missing_counts > 0
        ]

        if not columns_with_missing.empty:
            errors.append(
                "Missing values found: "
                f"{columns_with_missing.to_dict()}"
            )

    # 3. Check numeric columns
    for column in numeric_columns:
        if column not in dataframe.columns:
            continue

        converted = pd.to_numeric(
            dataframe[column],
            errors="coerce",
        )

        invalid_values = (
            converted.isnull()
            & dataframe[column].notnull()
        )

        if invalid_values.any():
            errors.append(
                f"Column '{column}' contains "
                f"{int(invalid_values.sum())} non-numeric values"
            )

    # 4. Check uniqueness
    for column in unique_columns:
        if column not in dataframe.columns:
            continue

        duplicate_count = int(
            dataframe[column].duplicated().sum()
        )

        if duplicate_count > 0:
            errors.append(
                f"Column '{column}' contains "
                f"{duplicate_count} duplicate values"
            )

    # 5. Check minimum values
    for column, minimum in minimum_values.items():
        if column not in dataframe.columns:
            continue

        numeric_data = pd.to_numeric(
            dataframe[column],
            errors="coerce",
        )

        below_minimum = numeric_data < minimum
        count = int(below_minimum.sum())

        if count > 0:
            errors.append(
                f"Column '{column}' contains "
                f"{count} values below minimum {minimum}"
            )

    return {
        "valid": len(errors) == 0,
        "row_count": len(dataframe),
        "column_count": len(dataframe.columns),
        "errors": errors,
        "warnings": warnings,
    }
