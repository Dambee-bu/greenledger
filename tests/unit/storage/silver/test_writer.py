
import json
from uuid import uuid4

import pytest

from greenledger.storage.silver.writer import SilverWriter
from greenledger.transformations.exceptions import TransformationWriteError


def test_writer_creates_jsonl_file(tmp_path):
    writer = SilverWriter(tmp_path)
    transformation_id = uuid4()

    records = [
        {
            "meter_id": "MTR-001",
            "consumption_kwh": 12.5,
        },
        {
            "meter_id": "MTR-002",
            "consumption_kwh": 15.0,
        },
    ]

    output_path = writer.write(
        "smart_meter_csv",
        transformation_id,
        records,
    )

    assert output_path.exists()

    lines = output_path.read_text(encoding="utf-8").splitlines()

    assert len(lines) == 2
    assert json.loads(lines[0]) == records[0]
    assert json.loads(lines[1]) == records[1]


def test_writer_rejects_invalid_source_name(tmp_path):
    writer = SilverWriter(tmp_path)

    with pytest.raises(TransformationWriteError):
        writer.write("../outside", uuid4(), [])


def test_writer_supports_empty_records(tmp_path):
    writer = SilverWriter(tmp_path)

    output_path = writer.write(
        "smart_meter_csv",
        uuid4(),
        [],
    )

    assert output_path.exists()
    assert output_path.read_text(encoding="utf-8") == ""
