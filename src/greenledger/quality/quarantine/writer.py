
import json
from pathlib import Path
from typing import Any
from uuid import UUID

from greenledger.quality.models import ValidationReport


class QuarantineWriter:
    def __init__(self, base_path: str | Path = "data/quarantine"):
        self.base_path = Path(base_path)

    def write(
        self,
        source_name: str,
        extraction_id: UUID,
        records: list[dict[str, Any]],
        report: ValidationReport,
    ) -> Path | None:
        invalid_indices = {
            issue.record_index
            for issue in report.issues
            if issue.severity == "ERROR"
        }

        if not invalid_indices:
            return None

        output_dir = self.base_path / source_name
        output_dir.mkdir(parents=True, exist_ok=True)

        output_path = output_dir / f"{extraction_id}.jsonl"

        with output_path.open("w", encoding="utf-8") as file:
            for index in sorted(invalid_indices):
                if index >= len(records):
                    raise IndexError(f"Invalid record index: {index}")

                payload = {
                    "source_name": source_name,
                    "extraction_id": str(extraction_id),
                    "record_index": index,
                    "record": records[index],
                    "issues": [
                        issue.model_dump(mode="json")
                        for issue in report.issues
                        if issue.record_index == index
                    ],
                }
                file.write(json.dumps(payload, default=str) + "\n")

        return output_path
