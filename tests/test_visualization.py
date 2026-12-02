import pandas as pd
import pytest

from scipipe.analysis.visualization import (
    generate_analysis_plots,
)


def test_generates_histograms_and_correlation_heatmap(
    tmp_path,
):
    dataframe = pd.DataFrame(
        {
            "energy_gev": [10.0, 20.0, 30.0, 40.0],
            "eta": [0.1, 0.2, 0.3, 0.4],
            "weight": [1.0, 2.0, 3.0, 4.0],
        }
    )

    result = generate_analysis_plots(
        dataframe,
        tmp_path,
    )

    assert len(result["histograms"]) == 3

    for path in result["histograms"].values():
        assert path.endswith(".png")
        assert __import__("pathlib").Path(path).is_file()

    assert result["correlation_heatmap"] is not None
    assert __import__("pathlib").Path(
        result["correlation_heatmap"]
    ).is_file()

    assert len(result["correlation_columns"]) == 3
    assert result["skipped_columns"] == []


def test_generates_only_histogram_for_one_numeric_column(
    tmp_path,
):
    dataframe = pd.DataFrame(
        {
            "energy_gev": [10.0, 20.0, 30.0],
        }
    )

    result = generate_analysis_plots(
        dataframe,
        tmp_path,
    )

    assert len(result["histograms"]) == 1
    assert result["correlation_heatmap"] is None


def test_skips_empty_and_non_numeric_columns(tmp_path):
    dataframe = pd.DataFrame(
        {
            "energy_gev": [10.0, 20.0, 30.0],
            "empty_column": [None, None, None],
            "particle": ["muon", "electron", "muon"],
        }
    )

    result = generate_analysis_plots(
        dataframe,
        tmp_path,
    )

    assert "energy_gev" in result["histograms"]
    assert "empty_column" in result["skipped_columns"]
    assert "particle" in result["skipped_columns"]


def test_skips_missing_selected_columns(tmp_path):
    dataframe = pd.DataFrame(
        {
            "energy_gev": [10.0, 20.0, 30.0],
        }
    )

    result = generate_analysis_plots(
        dataframe,
        tmp_path,
        columns=["energy_gev", "missing_column"],
    )

    assert "energy_gev" in result["histograms"]
    assert "missing_column" in result["skipped_columns"]


def test_rejects_invalid_histogram_bins(tmp_path):
    dataframe = pd.DataFrame(
        {
            "energy_gev": [10.0, 20.0, 30.0],
        }
    )

    with pytest.raises(
        ValueError,
        match="Histogram bins must be at least 1",
    ):
        generate_analysis_plots(
            dataframe,
            tmp_path,
            bins=0,
        )


def test_handles_constant_numeric_columns(tmp_path):
    dataframe = pd.DataFrame(
        {
            "energy_gev": [10.0, 10.0, 10.0],
            "eta": [0.1, 0.2, 0.3],
        }
    )

    result = generate_analysis_plots(
        dataframe,
        tmp_path,
    )

    assert len(result["histograms"]) == 2
    assert result["correlation_columns"] == ["eta"]
    assert result["correlation_heatmap"] is None
