from greenledger.ingestion.base import BaseExtractor


class MockExtractor(BaseExtractor):
    def extract_records(self):
        return [
            {"meter_id": "MTR-001", "consumption_kwh": 14.75},
            {"meter_id": "MTR-002", "consumption_kwh": 22.50},
        ]


def test_extractor_returns_standardised_result():
    result = MockExtractor("smart_meter_csv").extract()

    assert result.source_name == "smart_meter_csv"
    assert result.record_count == 2


def test_extracted_records_preserve_original_payload():
    result = MockExtractor("smart_meter_csv").extract()

    assert result.records[0].payload == {
        "meter_id": "MTR-001",
        "consumption_kwh": 14.75,
    }


def test_extraction_records_have_timezone_aware_timestamps():
    result = MockExtractor("smart_meter_csv").extract()

    for record in result.records:
        assert record.extracted_at.tzinfo is not None


def test_extraction_has_unique_identifier():
    extractor = MockExtractor("smart_meter_csv")

    first = extractor.extract()
    second = extractor.extract()

    assert first.extraction_id != second.extraction_id


def test_extraction_duration_is_non_negative():
    result = MockExtractor("smart_meter_csv").extract()

    assert result.duration_seconds >= 0


def test_extraction_timestamps_are_timezone_aware():
    result = MockExtractor("smart_meter_csv").extract()

    assert result.started_at.tzinfo is not None
    assert result.completed_at.tzinfo is not None


def test_extractor_rejects_empty_source_name():
    import pytest

    with pytest.raises(ValueError):
        MockExtractor("   ")
