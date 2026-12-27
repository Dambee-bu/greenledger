from uuid import uuid4

import pytest

from greenledger.storage.silver.writer import SilverWriter
from greenledger.transformations.exceptions import TransformationDataError
from greenledger.transformations.pipeline import SilverPipeline


def sample_record():
    return {
        "meter_id": "MTR-001",
        "reading_timestamp": "2026-12-26T10:00:00+00:00",
        "consumption_kwh": 12.5,
        "region": "Greater Accra",
    }


def test_pipeline_transforms_and_writes_records(tmp_path):
    pipeline = SilverPipeline(SilverWriter(tmp_path))

    result = pipeline.transform_meters(
        [sample_record()],
        uuid4(),
    )

    assert result.input_records == 1
    assert result.output_records == 1
    assert result.rejected_records == 0
    assert result.record_count_reconciles
    assert result.output_path is not None


def test_pipeline_reconciles_rejected_records(tmp_path):
    pipeline = SilverPipeline(SilverWriter(tmp_path))

    result = pipeline.transform_meters(
        [sample_record(), {"meter_id": "INVALID"}],
        uuid4(),
    )

    assert result.input_records == 2
    assert result.output_records == 1
    assert result.rejected_records == 1
    assert result.record_count_reconciles


def test_pipeline_rejects_non_list_input(tmp_path):
    pipeline = SilverPipeline(SilverWriter(tmp_path))

    with pytest.raises(TransformationDataError):
        pipeline.transform_meters("invalid", uuid4())
