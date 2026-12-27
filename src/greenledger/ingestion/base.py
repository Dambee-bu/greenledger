from abc import ABC, abstractmethod
from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from greenledger.ingestion.models import ExtractionResult, IngestionRecord


class BaseExtractor(ABC):
    def __init__(self, source_name: str):
        if not source_name.strip():
            raise ValueError("Source name cannot be empty")
        self.source_name = source_name

    @abstractmethod
    def extract_records(self) -> list[dict[str, Any]]:
        pass

    def extract(self, extraction_id: UUID | None = None) -> ExtractionResult:
        started_at = datetime.now(UTC)
        run_id = extraction_id or uuid4()

        raw_records = self.extract_records()
        completed_at = datetime.now(UTC)

        records = [
            IngestionRecord(
                source_name=self.source_name,
                extracted_at=completed_at,
                payload=record,
            )
            for record in raw_records
        ]

        return ExtractionResult(
            extraction_id=run_id,
            source_name=self.source_name,
            started_at=started_at,
            completed_at=completed_at,
            records=records,
        )
