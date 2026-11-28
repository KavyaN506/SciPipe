import awkward as ak
import numpy as np
import pytest
import uproot

from scipipe.ingestion.root_reader import read_root_dataset


@pytest.fixture
def sample_root_file(tmp_path):
    """Create a small ROOT file for testing."""
    file_path = tmp_path / "sample.root"

    with uproot.recreate(file_path) as root_file:
        root_file["Events"] = {
            "event_id": np.array([1001, 1002, 1003]),
            "energy_gev": np.array([45.2, 62.8, 38.4]),
        }

    return file_path


def test_read_root_dataset_success(sample_root_file):
    arrays, metadata = read_root_dataset(
        sample_root_file,
        tree_name="Events",
    )

    assert isinstance(arrays, ak.Array)
    assert len(arrays) == 3
    assert metadata["format"] == "root"
    assert metadata["tree_name"] == "Events"
    assert metadata["entry_count"] == 3
    assert "event_id" in metadata["available_branches"]
    assert metadata["checksum_sha256"]


def test_read_selected_branches(sample_root_file):
    arrays, metadata = read_root_dataset(
        sample_root_file,
        tree_name="Events",
        branches=["energy_gev"],
    )

    assert arrays.fields == ["energy_gev"]
    assert metadata["selected_branches"] == ["energy_gev"]


def test_missing_root_file(tmp_path):
    missing_file = tmp_path / "missing.root"

    with pytest.raises(FileNotFoundError):
        read_root_dataset(missing_file, tree_name="Events")


def test_missing_tree(sample_root_file):
    with pytest.raises(KeyError, match="not found"):
        read_root_dataset(
            sample_root_file,
            tree_name="MissingTree",
        )


def test_missing_branch(sample_root_file):
    with pytest.raises(KeyError, match="Branches not found"):
        read_root_dataset(
            sample_root_file,
            tree_name="Events",
            branches=["missing_branch"],
        )


def test_empty_root_file(tmp_path):
    empty_file = tmp_path / "empty.root"
    empty_file.touch()

    with pytest.raises(ValueError, match="empty"):
        read_root_dataset(empty_file, tree_name="Events")
