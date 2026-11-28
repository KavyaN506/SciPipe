
from typing import Any

import pandas as pd


SUPPORTED_OPERATIONS = {
    "multiply",
    "divide",
    "add",
    "subtract",
}


def apply_transformations(
    dataframe: pd.DataFrame,
    config: dict[str, Any] | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """
    Apply configured numerical transformations and filters.

    Supported column operations:
    multiply, divide, add, subtract.

    Supported filters:
    minimum and maximum values for a column.
    """
    config = config or {}

    processed = dataframe.copy()

    initial_rows = len(processed)
    transformations_applied = []
    filters_applied = []

    # Create or transform columns.
    for transformation in config.get("add_columns", []):
        name = transformation.get("name")
        source = transformation.get("source")
        operation = transformation.get("operation")
        factor = transformation.get("factor")

        if not name:
            raise ValueError(
                "Transformation requires a target column name"
            )

        if source not in processed.columns:
            raise ValueError(
                f"Source column '{source}' not found"
            )

        if operation not in SUPPORTED_OPERATIONS:
            raise ValueError(
                f"Unsupported operation: {operation}"
            )

        if not isinstance(factor, (int, float)):
            raise ValueError(
                f"Transformation factor for '{name}' "
                "must be numeric"
            )

        if operation == "divide" and factor == 0:
            raise ValueError(
                f"Cannot divide column '{source}' by zero"
            )

        source_values = processed[source]

        if operation == "multiply":
            result = source_values * factor
        elif operation == "divide":
            result = source_values / factor
        elif operation == "add":
            result = source_values + factor
        else:
            result = source_values - factor

        processed[name] = result

        transformations_applied.append({
            "target": name,
            "source": source,
            "operation": operation,
            "factor": factor,
        })

    # Apply configured event-selection filters.
    for filter_config in config.get("filters", []):
        column = filter_config.get("column")

        if column not in processed.columns:
            raise ValueError(
                f"Filter column '{column}' not found"
            )

        minimum = filter_config.get("minimum")
        maximum = filter_config.get("maximum")

        rows_before = len(processed)

        if minimum is not None:
            processed = processed[
                processed[column] >= minimum
            ]

        if maximum is not None:
            processed = processed[
                processed[column] <= maximum
            ]

        filters_applied.append({
            "column": column,
            "minimum": minimum,
            "maximum": maximum,
            "rows_before": rows_before,
            "rows_after": len(processed),
        })

    metadata = {
        "input_rows": initial_rows,
        "output_rows": len(processed),
        "rows_removed": initial_rows - len(processed),
        "transformations": transformations_applied,
        "filters": filters_applied,
    }

    return processed, metadata
