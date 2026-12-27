from pathlib import Path

from greenledger.ingestion.models import ExtractionResult


class BronzeWriter:
    """Persist extracted records as newline-delimited JSON."""

    def __init__(self, base_path: str | Path = "data/bronze"):
        self.base_path = Path(base_path)

    def write(self, result: ExtractionResult) -> Path:
        source_directory = self.base_path / result.source_name
        source_directory.mkdir(parents=True, exist_ok=True)

        output_file = source_directory / f"{result.extraction_id}.jsonl"

        with output_file.open("w", encoding="utf-8") as file:
            for record in result.records:
                file.write(record.model_dump_json() + "\n")

        return output_file
