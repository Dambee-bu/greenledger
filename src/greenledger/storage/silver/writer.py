
import json
from pathlib import Path
from typing import Any
from uuid import UUID

from greenledger.transformations.exceptions import TransformationWriteError


class SilverWriter:
    def __init__(self, base_path: str | Path = "data/silver"):
        self.base_path = Path(base_path)

    def write(
        self,
        source_name: str,
        transformation_id: UUID,
        records: list[dict[str, Any]],
    ) -> Path:
        if not source_name or Path(source_name).name != source_name:
            raise TransformationWriteError("Invalid source name")

        output_dir = self.base_path / source_name
        output_path = output_dir / f"{transformation_id}.jsonl"

        try:
            output_dir.mkdir(parents=True, exist_ok=True)

            with output_path.open("w", encoding="utf-8") as file:
                for record in records:
                    file.write(
                        json.dumps(
                            record,
                            ensure_ascii=False,
                            allow_nan=False,
                        ) + "\n"
                    )

            return output_path

        except (OSError, TypeError, ValueError) as exc:
            raise TransformationWriteError(
                f"Failed to write Silver data: {exc}"
            ) from exc
