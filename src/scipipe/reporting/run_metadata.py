import json
from pathlib import Path
from typing import Any


def write_run_metadata(
    metadata: dict[str, Any],
    output_path: str | Path,
) -> Path:
    """Write metadata describing a completed pipeline run."""
    metadata_path = Path(output_path)
    metadata_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with metadata_path.open("w", encoding="utf-8") as file:
        json.dump(
            metadata,
            file,
            indent=4,
            ensure_ascii=False,
            allow_nan=False,
        )

    return metadata_path
