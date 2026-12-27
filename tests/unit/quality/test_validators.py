
from greenledger.quality.validators import RecordValidator


def test_valid_meter_records_pass():
    records = [
        {
            "meter_id": "MTR-001",
            "reading_timestamp": "2026-12-25T10:00:00+00:00",
            "consumption_kwh": 12.5,
            "region": "Greater Accra",
        }
    ]

    report = RecordValidator("meter_csv").validate(records)

    assert report.passed
    assert report.valid_records == 1
    assert report.invalid_records == 0


def test_negative_consumption_fails():
    records = [
        {
            "meter_id": "MTR-001",
            "reading_timestamp": "2026-12-25T10:00:00+00:00",
            "consumption_kwh": -12.5,
            "region": "Greater Accra",
        }
    ]

    report = RecordValidator("meter_csv").validate(records)

    assert not report.passed
    assert report.invalid_records == 1


def test_duplicate_meter_readings_fail():
    records = [
        {
            "meter_id": "MTR-001",
            "reading_timestamp": "2026-12-25T10:00:00+00:00",
            "consumption_kwh": 12.5,
            "region": "Greater Accra",
        },
        {
            "meter_id": "MTR-001",
            "reading_timestamp": "2026-12-25T10:00:00+00:00",
            "consumption_kwh": 15.0,
            "region": "Greater Accra",
        },
    ]

    report = RecordValidator("meter_csv").validate(records)

    assert report.invalid_records == 2
    assert report.valid_records == 0


def test_valid_agent_submission_passes():
    records = [
        {
            "agent_id": "AGT-001",
            "submission_id": "SUB-001",
            "submitted_at": "2026-12-25T10:00:00+00:00",
            "readings": [{"meter_id": "MTR-001"}],
        }
    ]

    report = RecordValidator("field_agent_json").validate(records)

    assert report.passed
