"""Scientific dataset schema and quality validation."""

from typing import Any

import pandas as pd


def validate_dataframe(
    dataframe: pd.DataFrame,
    required_columns: list[str] | None = None,
    numeric_columns: list[str] | None = None,
    unique_columns: list[str] | None = None,
    minimum_values: dict[str, float] | None = None,
    allow_missing_values: bool = False,
    maximum_values: dict[str, float] | None = None,
    range_values: dict[str, list[float]] | None = None,
    outlier_columns: list[str] | None = None,
    iqr_multiplier: float = 1.5,
) -> dict[str, Any]:
    """
    Validate a DataFrame against configurable scientific data rules.

    Validation covers:
    - Required columns
    - Missing values
    - Numeric data types
    - Uniqueness
    - Minimum values
    - Maximum values
    - Value ranges
    - IQR-based statistical outlier warnings

    The original DataFrame is not modified.
    """

    errors = []
    warnings = []

    required_columns = required_columns or []
    numeric_columns = numeric_columns or []
    unique_columns = unique_columns or []
    minimum_values = minimum_values or {}
    maximum_values = maximum_values or {}
    range_values = range_values or {}
    outlier_columns = outlier_columns or []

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

    # 6. Check maximum values
    for column, maximum in maximum_values.items():
        if column not in dataframe.columns:
            continue

        numeric_data = pd.to_numeric(
            dataframe[column],
            errors="coerce",
        )

        above_maximum = numeric_data > maximum
        count = int(above_maximum.sum())

        if count > 0:
            errors.append(
                f"Column '{column}' contains "
                f"{count} values above maximum {maximum}"
            )

    # 7. Check configured value ranges
    for column, bounds in range_values.items():
        if column not in dataframe.columns:
            continue

        if (
            not isinstance(bounds, (list, tuple))
            or len(bounds) != 2
        ):
            errors.append(
                f"Invalid range configuration for '{column}': "
                "expected [minimum, maximum]"
            )
            continue

        lower_bound, upper_bound = bounds

        if lower_bound > upper_bound:
            errors.append(
                f"Invalid range configuration for '{column}': "
                "minimum exceeds maximum"
            )
            continue

        numeric_data = pd.to_numeric(
            dataframe[column],
            errors="coerce",
        )

        outside_range = (
            (numeric_data < lower_bound)
            | (numeric_data > upper_bound)
        )

        count = int(outside_range.sum())

        if count > 0:
            errors.append(
                f"Column '{column}' contains "
                f"{count} values outside range "
                f"[{lower_bound}, {upper_bound}]"
            )

    # 8. Validate IQR multiplier configuration
    if (
        not isinstance(iqr_multiplier, (int, float))
        or isinstance(iqr_multiplier, bool)
        or not pd.notna(iqr_multiplier)
        or iqr_multiplier <= 0
    ):
        errors.append(
            "Invalid IQR multiplier: "
            "must be a positive numeric value"
        )

    else:
        # 9. Detect statistical outliers using IQR
        for column in outlier_columns:
            if column not in dataframe.columns:
                continue

            numeric_data = pd.to_numeric(
                dataframe[column],
                errors="coerce",
            ).dropna()

            if numeric_data.empty:
                warnings.append(
                    f"IQR outlier detection skipped for '{column}': "
                    "no numeric values available"
                )
                continue

            q1 = numeric_data.quantile(0.25)
            q3 = numeric_data.quantile(0.75)
            iqr = q3 - q1

            lower_bound = q1 - iqr_multiplier * iqr
            upper_bound = q3 + iqr_multiplier * iqr

            outliers = (
                (numeric_data < lower_bound)
                | (numeric_data > upper_bound)
            )

            outlier_count = int(outliers.sum())

            if outlier_count > 0:
                warnings.append(
                    f"Column '{column}' contains "
                    f"{outlier_count} statistical outliers "
                    f"using IQR bounds "
                    f"[{lower_bound:.4f}, {upper_bound:.4f}]"
                )

    return {
        "valid": len(errors) == 0,
        "row_count": len(dataframe),
        "column_count": len(dataframe.columns),
        "errors": errors,
        "warnings": warnings,
    }
