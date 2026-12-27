
from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, model_validator


class TransformationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    transformation_id: UUID = Field(default_factory=uuid4)
    source_name: str = Field(min_length=1)
    started_at: datetime
    completed_at: datetime
    input_records: int = Field(ge=0)
    output_records: int = Field(ge=0)
    rejected_records: int = Field(ge=0)
    output_path: str | None = None

    @model_validator(mode="after")
    def validate_result(self):
        if (
            self.started_at.tzinfo is None
            or self.started_at.utcoffset() is None
            or self.completed_at.tzinfo is None
            or self.completed_at.utcoffset() is None
        ):
            raise ValueError("Transformation timestamps must be timezone-aware")

        if self.completed_at < self.started_at:
            raise ValueError("Completion cannot precede start time")

        if self.input_records != self.output_records + self.rejected_records:
            raise ValueError("Transformation record counts do not reconcile")

        return self

    @property
    def duration_seconds(self) -> float:
        return (self.completed_at - self.started_at).total_seconds()

    @property
    def record_count_reconciles(self) -> bool:
        return (
            self.input_records
            == self.output_records + self.rejected_records
        )
