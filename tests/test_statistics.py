import pandas as pd
import pytest

from scipipe.analysis.statistics import (
    calculate_summary_statistics,
)


def test_calculates_statistics_for_numeric_columns():
    dataframe = pd.DataFrame(
        {
            "energy_gev": [10.0, 20.0, 30.0],
            "event_id": [1, 2, 3],
            "particle": ["muon", "electron", "muon"],
        }
    )

    result = calculate_summary_statistics(dataframe)

    assert result["energy_gev"]["count"] == 3
    assert result["energy_gev"]["mean"] == 20.0
    assert result["energy_gev"]["std"] == pytest.approx(10.0)
    assert result["energy_gev"]["min"] == 10.0
    assert result["energy_gev"]["max"] == 30.0

    assert "particle" not in result


def test_ignores_missing_values():
    dataframe = pd.DataFrame(
        {
            "energy_gev": [10.0, None, 30.0],
        }
    )

    result = calculate_summary_statistics(dataframe)

    assert result["energy_gev"]["count"] == 2
    assert result["energy_gev"]["mean"] == 20.0


def test_handles_empty_numeric_column():
    dataframe = pd.DataFrame(
        {
            "energy_gev": [None, None],
        }
    )

    result = calculate_summary_statistics(dataframe)

    assert result["energy_gev"]["count"] == 0
    assert result["energy_gev"]["mean"] is None
    assert result["energy_gev"]["min"] is None
    assert result["energy_gev"]["max"] is None


def test_handles_single_value_standard_deviation():
    dataframe = pd.DataFrame(
        {
            "energy_gev": [42.0],
        }
    )

    result = calculate_summary_statistics(dataframe)

    assert result["energy_gev"]["std"] is None
