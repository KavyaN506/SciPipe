import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def write_validation_report(
    metadata: dict[str, Any],
    validation: dict[str, Any],
    output_path: str | Path,
) -> Path:
    """Write dataset metadata and validation results to JSON."""
    report_path = Path(output_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    report = {
        "report_version": "1.0",
        "generated_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "dataset": metadata,
        "validation": validation,
    }

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    return report_path
