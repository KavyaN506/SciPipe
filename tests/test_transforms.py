
import pandas as pd
import pytest

from scipipe.processing.transforms import apply_transformations


def test_multiply_transformation():
    dataframe = pd.DataFrame({
        "energy_gev": [1.0, 2.5, 4.0],
    })

    result, metadata = apply_transformations(
        dataframe,
        {
            "add_columns": [
                {
                    "name": "energy_mev",
                    "source": "energy_gev",
                    "operation": "multiply",
                    "factor": 1000,
                }
            ]
        },
    )

    assert result["energy_mev"].tolist() == [
        1000.0,
        2500.0,
        4000.0,
    ]
    assert metadata["input_rows"] == 3
    assert metadata["output_rows"] == 3


def test_add_transformation():
    dataframe = pd.DataFrame({
        "value": [10, 20, 30],
    })

    result, _ = apply_transformations(
        dataframe,
        {
            "add_columns": [
                {
                    "name": "adjusted",
                    "source": "value",
                    "operation": "add",
                    "factor": 5,
                }
            ]
        },
    )

    assert result["adjusted"].tolist() == [15, 25, 35]


def test_minimum_filter():
    dataframe = pd.DataFrame({
        "energy_gev": [10, 20, 30, 40],
    })

    result, metadata = apply_transformations(
        dataframe,
        {
            "filters": [
                {
                    "column": "energy_gev",
                    "minimum": 25,
                }
            ]
        },
    )

    assert result["energy_gev"].tolist() == [30, 40]
    assert metadata["rows_removed"] == 2


def test_range_filter():
    dataframe = pd.DataFrame({
        "energy_gev": [10, 20, 30, 40, 50],
    })

    result, _ = apply_transformations(
        dataframe,
        {
            "filters": [
                {
                    "column": "energy_gev",
                    "minimum": 20,
                    "maximum": 40,
                }
            ]
        },
    )

    assert result["energy_gev"].tolist() == [20, 30, 40]


def test_missing_source_column():
    dataframe = pd.DataFrame({"value": [1, 2]})

    with pytest.raises(ValueError, match="Source column"):
        apply_transformations(
            dataframe,
            {
                "add_columns": [
                    {
                        "name": "new_value",
                        "source": "missing",
                        "operation": "multiply",
                        "factor": 2,
                    }
                ]
            },
        )


def test_division_by_zero():
    dataframe = pd.DataFrame({"value": [1, 2]})

    with pytest.raises(ValueError, match="zero"):
        apply_transformations(
            dataframe,
            {
                "add_columns": [
                    {
                        "name": "result",
                        "source": "value",
                        "operation": "divide",
                        "factor": 0,
                    }
                ]
            },
        )


def test_original_dataframe_is_not_modified():
    dataframe = pd.DataFrame({"value": [1, 2, 3]})

    apply_transformations(
        dataframe,
        {
            "add_columns": [
                {
                    "name": "scaled",
                    "source": "value",
                    "operation": "multiply",
                    "factor": 10,
                }
            ]
        },
    )

    assert "scaled" not in dataframe.columns
