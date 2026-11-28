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
