from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class IngestionRecord(BaseModel):
    """Standardised representation of an extracted source record."""

    model_config = ConfigDict(extra="forbid")

    source_name: str = Field(min_length=1)
    source_record_id: str | None = None
    extracted_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    schema_version: str | None = None
    payload: dict[str, Any]


class ExtractionResult(BaseModel):
    """Container for records extracted from a single source."""

    model_config = ConfigDict(extra="forbid")

    extraction_id: UUID = Field(default_factory=uuid4)
    source_name: str = Field(min_length=1)
    started_at: datetime
    completed_at: datetime
    records: list[IngestionRecord] = Field(default_factory=list)

    @property
    def record_count(self) -> int:
        return len(self.records)

    @property
    def duration_seconds(self) -> float:
        return (self.completed_at - self.started_at).total_seconds()
