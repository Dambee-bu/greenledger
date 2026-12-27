from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from greenledger.storage.silver.writer import SilverWriter
from greenledger.transformations.exceptions import TransformationDataError
from greenledger.transformations.meters import MeterTransformer
from greenledger.transformations.models import TransformationResult


class SilverPipeline:
    def __init__(self, writer: SilverWriter | None = None):
        self.writer = writer or SilverWriter()

    def transform_meters(
        self,
        records: list[dict[str, Any]],
        extraction_id: UUID,
    ) -> TransformationResult:
        if not isinstance(records, list):
            raise TransformationDataError("Input records must be a list")

        started_at = datetime.now(UTC)
        transformation_id = uuid4()

        transformed, rejected = MeterTransformer().transform(records)

        output_path = self.writer.write(
            "meters",
            transformation_id,
            transformed,
        )

        completed_at = datetime.now(UTC)

        return TransformationResult(
            transformation_id=transformation_id,
            source_name="smart_meter_csv",
            started_at=started_at,
            completed_at=completed_at,
            input_records=len(records),
            output_records=len(transformed),
            rejected_records=rejected,
            output_path=str(output_path),
        )
