import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def write_analysis_report(
    summary_statistics: dict[str, Any],
    visualization: dict[str, Any],
    output_path: str | Path,
    dataset: dict[str, Any] | None = None,
) -> Path:
    """Write a JSON report containing scientific analysis results."""

    report = {
        "generated_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "dataset": dataset or {},
        "summary_statistics": summary_statistics,
        "visualization": visualization,
    }

    output_file = Path(output_path)
    output_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with output_file.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            report,
            file,
            indent=4,
            allow_nan=False,
        )

    return output_file.resolve()
