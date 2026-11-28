import pytest

from scipipe.ingestion.csv_reader import read_csv_dataset


SAMPLE_PATH = "data/sample/sample.csv"


def test_read_csv_dataset():
    dataframe, metadata = read_csv_dataset(
        SAMPLE_PATH,
        required_columns=["event_id", "energy_gev"],
    )

    assert len(dataframe) == 5
    assert "energy_gev" in dataframe.columns
    assert metadata["format"] == "csv"
    assert metadata["row_count"] == 5
    assert metadata["column_count"] == 4
    assert len(metadata["sha256"]) == 64


def test_missing_file():
    with pytest.raises(FileNotFoundError):
        read_csv_dataset("data/sample/missing.csv")


def test_missing_required_column():
    with pytest.raises(ValueError, match="Missing required columns"):
        read_csv_dataset(
            SAMPLE_PATH,
            required_columns=["nonexistent_column"],
        )


def test_empty_file(tmp_path):
    empty_file = tmp_path / "empty.csv"
    empty_file.write_text("")

    with pytest.raises(ValueError, match="Dataset is empty"):
        read_csv_dataset(empty_file)
