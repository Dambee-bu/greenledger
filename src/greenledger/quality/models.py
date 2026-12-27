from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class ValidationSeverity(StrEnum):
    ERROR = "ERROR"
    WARNING = "WARNING"


class ValidationIssue(BaseModel):
    record_index: int = Field(ge=0)
    field: str
    rule: str
    message: str
    severity: ValidationSeverity = ValidationSeverity.ERROR


class ValidationReport(BaseModel):
    report_id: UUID = Field(default_factory=uuid4)
    source_name: str
    validated_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )
    total_records: int = Field(ge=0)
    valid_records: int = Field(ge=0)
    invalid_records: int = Field(ge=0)
    issues: list[ValidationIssue] = Field(default_factory=list)

    @property
    def passed(self) -> bool:
        return self.invalid_records == 0