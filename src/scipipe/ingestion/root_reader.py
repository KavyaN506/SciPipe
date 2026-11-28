from pathlib import Path

import awkward as ak
import uproot

from scipipe.ingestion.csv_reader import calculate_file_checksum


def read_root_dataset(
    path: str | Path,
    tree_name: str,
    branches: list[str] | None = None,
) -> tuple[ak.Array, dict]:
    """
    Read a ROOT tree and return its data with file metadata.

    Parameters
    ----------
    path:
        Path to the ROOT file.
    tree_name:
        Name of the TTree or compatible tree object.
    branches:
        Optional list of branches to read. If None, read all branches.

    Returns
    -------
    tuple
        Awkward Array containing the selected data, and metadata.
    """
    file_path = Path(path)

    if not file_path.exists():
        raise FileNotFoundError(f"ROOT file not found: {file_path}")

    if not file_path.is_file():
        raise ValueError(f"Path is not a file: {file_path}")

    if file_path.stat().st_size == 0:
        raise ValueError(f"ROOT file is empty: {file_path}")

    with uproot.open(file_path) as root_file:
        if tree_name not in root_file:
            available_objects = list(root_file.keys())
            raise KeyError(
                f"Tree '{tree_name}' not found. "
                f"Available ROOT objects: {available_objects}"
            )

        tree = root_file[tree_name]

        available_branches = list(tree.keys())

        if branches is not None:
            missing_branches = [
                branch for branch in branches
                if branch not in available_branches
            ]

            if missing_branches:
                raise KeyError(
                    f"Branches not found: {missing_branches}. "
                    f"Available branches: {available_branches}"
                )

            selected_branches = branches
        else:
            selected_branches = available_branches

        arrays = tree.arrays(
            expressions=selected_branches,
            library="ak",
        )

        metadata = {
            "source": str(file_path.resolve()),
            "format": "root",
            "tree_name": tree_name,
            "file_size_bytes": file_path.stat().st_size,
            "entry_count": tree.num_entries,
            "available_branches": available_branches,
            "selected_branches": selected_branches,
            "checksum_sha256": calculate_file_checksum(file_path),
        }

    return arrays, metadata
