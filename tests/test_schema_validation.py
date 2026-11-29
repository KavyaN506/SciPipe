import pandas as pd

from scipipe.validation.schema import validate_dataframe


def test_valid_scientific_data():
    dataframe = pd.DataFrame({
        "event_id": [1001, 1002, 1003],
        "energy_gev": [45.2, 62.8, 38.4],
        "eta": [0.31, -1.12, 0.76],
    })

    report = validate_dataframe(
        dataframe,
        required_columns=["event_id", "energy_gev"],
        numeric_columns=["energy_gev", "eta"],
        unique_columns=["event_id"],
        minimum_values={"energy_gev": 0},
    )

    assert report["valid"] is True
    assert report["errors"] == []
    assert report["row_count"] == 3


def test_missing_required_column():
    dataframe = pd.DataFrame({
        "event_id": [1001],
    })

    report = validate_dataframe(
        dataframe,
        required_columns=["event_id", "energy_gev"],
    )

    assert report["valid"] is False
    assert any(
        "Missing required columns" in error
        for error in report["errors"]
    )


def test_missing_values_are_detected():
    dataframe = pd.DataFrame({
        "event_id": [1001, 1002],
        "energy_gev": [45.2, None],
    })

    report = validate_dataframe(dataframe)

    assert report["valid"] is False
    assert any(
        "Missing values" in error
        for error in report["errors"]
    )


def test_non_numeric_values_are_detected():
    dataframe = pd.DataFrame({
        "energy_gev": [45.2, "invalid"],
    })

    report = validate_dataframe(
        dataframe,
        numeric_columns=["energy_gev"],
    )

    assert report["valid"] is False
    assert any(
        "non-numeric values" in error
        for error in report["errors"]
    )


def test_duplicate_event_ids_are_detected():
    dataframe = pd.DataFrame({
        "event_id": [1001, 1002, 1002],
    })

    report = validate_dataframe(
        dataframe,
        unique_columns=["event_id"],
    )

    assert report["valid"] is False
    assert any(
        "duplicate values" in error
        for error in report["errors"]
    )


def test_values_below_minimum_are_detected():
    dataframe = pd.DataFrame({
        "energy_gev": [45.2, -2.0],
    })

    report = validate_dataframe(
        dataframe,
        minimum_values={"energy_gev": 0},
    )

    assert report["valid"] is False
    assert any(
        "below minimum" in error
        for error in report["errors"]
    )


def test_missing_values_can_be_allowed():
    dataframe = pd.DataFrame({
        "energy_gev": [45.2, None],
    })

    report = validate_dataframe(
        dataframe,
        allow_missing_values=True,
    )

    assert report["valid"] is True
def test_values_above_maximum_are_detected():
    dataframe = pd.DataFrame({
        "energy_gev": [45.2, 120.0, 62.8],
    })

    report = validate_dataframe(
        dataframe,
        maximum_values={"energy_gev": 100},
    )

    assert report["valid"] is False
    assert any(
        "above maximum" in error
        for error in report["errors"]
    )


def test_values_within_range_are_valid():
    dataframe = pd.DataFrame({
        "eta": [-1.5, 0.0, 1.5],
    })

    report = validate_dataframe(
        dataframe,
        range_values={"eta": [-2.5, 2.5]},
    )

    assert report["valid"] is True
    assert report["errors"] == []


def test_values_outside_range_are_detected():
    dataframe = pd.DataFrame({
        "eta": [-3.0, 0.0, 3.0],
    })

    report = validate_dataframe(
        dataframe,
        range_values={"eta": [-2.5, 2.5]},
    )

    assert report["valid"] is False
    assert any(
        "outside range" in error
        for error in report["errors"]
    )


def test_range_boundary_values_are_valid():
    dataframe = pd.DataFrame({
        "eta": [-2.5, 2.5],
    })

    report = validate_dataframe(
        dataframe,
        range_values={"eta": [-2.5, 2.5]},
    )

    assert report["valid"] is True


def test_invalid_range_configuration_is_detected():
    dataframe = pd.DataFrame({
        "eta": [0.0, 1.0],
    })

    report = validate_dataframe(
        dataframe,
        range_values={"eta": [5.0, -5.0]},
    )

    assert report["valid"] is False
    assert any(
        "minimum exceeds maximum" in error
        for error in report["errors"]
    )


def test_invalid_range_structure_is_detected():
    dataframe = pd.DataFrame({
        "eta": [0.0, 1.0],
    })

    report = validate_dataframe(
        dataframe,
        range_values={"eta": [0.0]},
    )

    assert report["valid"] is False
    assert any(
        "Invalid range configuration" in error
        for error in report["errors"]
    )
def test_iqr_detects_statistical_outliers():
    dataframe = pd.DataFrame(
        {"energy_gev": [10, 12, 11, 13, 12, 100]}
    )

    report = validate_dataframe(
        dataframe,
        outlier_columns=["energy_gev"],
    )

    assert report["valid"] is True
    assert len(report["warnings"]) == 1
    assert "statistical outliers" in report["warnings"][0]


def test_iqr_does_not_invalidate_dataset():
    dataframe = pd.DataFrame(
        {"energy_gev": [10, 12, 11, 13, 12, 100]}
    )

    report = validate_dataframe(
        dataframe,
        outlier_columns=["energy_gev"],
    )

    assert report["valid"] is True
    assert report["errors"] == []
    assert report["warnings"] != []


def test_iqr_no_outliers_generates_no_warning():
    dataframe = pd.DataFrame(
        {"energy_gev": [10, 11, 12, 13, 14, 15]}
    )

    report = validate_dataframe(
        dataframe,
        outlier_columns=["energy_gev"],
    )

    assert report["valid"] is True
    assert report["warnings"] == []


def test_iqr_ignores_missing_values():
    dataframe = pd.DataFrame(
        {"energy_gev": [10, 12, 11, 13, None, 100]}
    )

    report = validate_dataframe(
        dataframe,
        outlier_columns=["energy_gev"],
        allow_missing_values=True,
    )

    assert report["valid"] is True
    assert any(
        "statistical outliers" in warning
        for warning in report["warnings"]
    )


def test_invalid_iqr_multiplier_is_detected():
    dataframe = pd.DataFrame(
        {"energy_gev": [10, 12, 11, 13, 12, 100]}
    )

    report = validate_dataframe(
        dataframe,
        outlier_columns=["energy_gev"],
        iqr_multiplier=-1,
    )

    assert report["valid"] is False
    assert any(
        "Invalid IQR multiplier" in error
        for error in report["errors"]
    )
