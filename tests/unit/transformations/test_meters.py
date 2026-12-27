
from greenledger.transformations.meters import MeterTransformer


def test_valid_meter_record_is_transformed():
    records = [
        {
            "meter_id": " MTR-001 ",
            "reading_timestamp": "2026-12-25T10:00:00+00:00",
            "consumption_kwh": "12.56789",
            "region": " Greater Accra ",
        }
    ]

    transformed, rejected = MeterTransformer().transform(records)

    assert rejected == 0
    assert len(transformed) == 1
    assert transformed[0]["meter_id"] == "MTR-001"
    assert transformed[0]["region"] == "Greater Accra"
    assert transformed[0]["consumption_kwh"] == 12.5679
    assert transformed[0]["reading_timestamp"].endswith("+00:00")


def test_naive_timestamp_is_rejected():
    records = [
        {
            "meter_id": "MTR-001",
            "reading_timestamp": "2026-12-25T10:00:00",
            "consumption_kwh": 12.5,
            "region": "Greater Accra",
        }
    ]

    transformed, rejected = MeterTransformer().transform(records)

    assert transformed == []
    assert rejected == 1


def test_negative_consumption_is_rejected():
    records = [
        {
            "meter_id": "MTR-001",
            "reading_timestamp": "2026-12-25T10:00:00+00:00",
            "consumption_kwh": -5,
            "region": "Greater Accra",
        }
    ]

    transformed, rejected = MeterTransformer().transform(records)

    assert transformed == []
    assert rejected == 1


def test_duplicate_readings_are_removed():
    record = {
        "meter_id": "MTR-001",
        "reading_timestamp": "2026-12-25T10:00:00+00:00",
        "consumption_kwh": 12.5,
        "region": "Greater Accra",
    }

    transformed, rejected = MeterTransformer().transform(
        [record, record.copy()]
    )

    assert len(transformed) == 1
    assert rejected == 1


def test_equivalent_timezones_are_duplicates():
    records = [
        {
            "meter_id": "MTR-001",
            "reading_timestamp": "2026-12-25T10:00:00+00:00",
            "consumption_kwh": 12.5,
            "region": "Greater Accra",
        },
        {
            "meter_id": "MTR-001",
            "reading_timestamp": "2026-12-25T11:00:00+01:00",
            "consumption_kwh": 13.0,
            "region": "Greater Accra",
        },
    ]

    transformed, rejected = MeterTransformer().transform(records)

    assert len(transformed) == 1
    assert rejected == 1
