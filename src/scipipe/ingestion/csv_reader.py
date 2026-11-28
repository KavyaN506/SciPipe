from pathlib import Path
import hashlib

import pandas as pd


def calculate_file_checksum(file_path: Path) -> str:
    """Calculate the SHA-256 checksum of a file."""
    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def read_csv_dataset(
    file_path: str | Path,
    required_columns: list[str] | None = None,
) -> tuple[pd.DataFrame, dict]:
    """
    Read a CSV dataset and return its data and metadata.

    Parameters
    ----------
    file_path:
        Path to the CSV file.
    required_columns:
        Columns that must exist in the dataset.

    Returns
    -------
    tuple:
        A pandas DataFrame and dataset metadata.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    if not path.is_file():
        raise ValueError(f"Expected a file, received: {path}")

    if path.stat().st_size == 0:
        raise ValueError(f"Dataset is empty: {path}")

    try:
        dataframe = pd.read_csv(path)
    except pd.errors.EmptyDataError as error:
        raise ValueError(f"CSV contains no data: {path}") from error
    except pd.errors.ParserError as error:
        raise ValueError(f"Invalid CSV format: {path}") from error

    if dataframe.empty:
        raise ValueError(f"CSV contains no records: {path}")

    if required_columns:
        missing_columns = [
            column
            for column in required_columns
            if column not in dataframe.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Missing required columns: {missing_columns}"
            )

    metadata = {
        "source": str(path.resolve()),
        "format": "csv",
        "file_size_bytes": path.stat().st_size,
        "row_count": len(dataframe),
        "column_count": len(dataframe.columns),
        "columns": dataframe.columns.tolist(),
        "sha256": calculate_file_checksum(path),
    }

    return dataframe, metadata
