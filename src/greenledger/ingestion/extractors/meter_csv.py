import csv
from pathlib import Path
from typing import Any

from greenledger.ingestion.base import BaseExtractor
from greenledger.ingestion.exceptions import SourceDataError


class MeterCSVExtractor(BaseExtractor):
    REQUIRED_COLUMNS = {
        "meter_id",
        "reading_timestamp",
        "consumption_kwh",
        "region",
    }

    def __init__(self, file_path: str | Path):
        super().__init__("smart_meter_csv")
        self.file_path = Path(file_path)

    def extract_records(self) -> list[dict[str, Any]]:
        if not self.file_path.exists():
            raise SourceDataError(f"Meter CSV file not found: {self.file_path}")

        if not self.file_path.is_file():
            raise SourceDataError(f"Meter CSV path is not a file: {self.file_path}")

        try:
            with self.file_path.open("r", encoding="utf-8-sig", newline="") as file:
                reader = csv.DictReader(file)

                if not reader.fieldnames:
                    raise SourceDataError("Meter CSV has no header.")

                columns = set(reader.fieldnames)
                missing = self.REQUIRED_COLUMNS - columns

                if missing:
                    raise SourceDataError(f"Missing required columns: {sorted(missing)}")

                records = []

                for row_number, row in enumerate(reader, start=2):
                    if None in row:
                        raise SourceDataError(f"Unexpected extra fields on row {row_number}.")

                    if any(
                        row[column] is None or not row[column].strip()
                        for column in self.REQUIRED_COLUMNS
                    ):
                        raise SourceDataError(f"Missing required value on row {row_number}.")

                    records.append(
                        {
                            "meter_id": row["meter_id"].strip(),
                            "reading_timestamp": row["reading_timestamp"].strip(),
                            "consumption_kwh": float(row["consumption_kwh"]),
                            "region": row["region"].strip(),
                        }
                    )

                return records

        except SourceDataError:
            raise
        except (OSError, csv.Error, ValueError) as exc:
            raise SourceDataError(f"Failed to read meter CSV: {exc}") from exc
