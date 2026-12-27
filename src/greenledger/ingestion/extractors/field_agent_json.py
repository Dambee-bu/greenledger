import json
from pathlib import Path
from typing import Any

from greenledger.ingestion.base import BaseExtractor
from greenledger.ingestion.exceptions import SourceDataError


class FieldAgentJSONExtractor(BaseExtractor):
    REQUIRED_FIELDS = {"agent_id", "submission_id", "submitted_at", "readings"}

    def __init__(self, file_path: str | Path):
        super().__init__("field_agent_json")
        self.file_path = Path(file_path)

    def extract_records(self) -> list[dict[str, Any]]:
        if not self.file_path.is_file():
            raise SourceDataError(f"JSON file not found: {self.file_path}")

        try:
            with self.file_path.open("r", encoding="utf-8-sig") as file:
                data = json.load(file)

            if not isinstance(data, list):
                raise SourceDataError("Expected a JSON array.")

            records = []

            for index, item in enumerate(data):
                if not isinstance(item, dict):
                    raise SourceDataError(f"Record {index} must be an object.")

                missing = self.REQUIRED_FIELDS - item.keys()
                if missing:
                    raise SourceDataError(f"Record {index} missing fields: {sorted(missing)}")

                if not isinstance(item["readings"], list):
                    raise SourceDataError(f"Record {index}: readings must be a list.")

                records.append(item)

            return records

        except SourceDataError:
            raise
        except (OSError, json.JSONDecodeError) as exc:
            raise SourceDataError(f"Failed to read field-agent JSON: {exc}") from exc
