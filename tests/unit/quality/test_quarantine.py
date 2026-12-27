
from uuid import uuid4

from greenledger.quality.models import (
    ValidationIssue,
    ValidationReport,
)
from greenledger.quality.quarantine.writer import QuarantineWriter


def test_invalid_records_are_quarantined(tmp_path):
    records = [
        {"meter_id": "MTR-001", "consumption_kwh": 10},
        {"meter_id": "MTR-002", "consumption_kwh": -5},
    ]

    report = ValidationReport(
        source_name="meter_csv",
        total_records=2,
        valid_records=1,
        invalid_records=1,
        issues=[
            ValidationIssue(
                record_index=1,
                field="consumption_kwh",
                rule="non_negative_numeric",
                message="Consumption cannot be negative.",
            )
        ],
    )

    writer = QuarantineWriter(tmp_path)
    path = writer.write("meter_csv", uuid4(), records, report)

    assert path is not None
    assert path.exists()
    assert len(path.read_text(encoding="utf-8").splitlines()) == 1
