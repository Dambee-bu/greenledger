import pytest

from greenledger.ingestion.exceptions import SourceDataError
from greenledger.ingestion.extractors.field_agent_json import FieldAgentJSONExtractor
from greenledger.ingestion.extractors.meter_csv import MeterCSVExtractor


def test_meter_csv_extraction():
    result = MeterCSVExtractor("data/samples/meters/meter_readings.csv").extract()

    assert result.record_count == 9130
    assert result.records[0].payload["meter_id"] == "MTR-001"


def test_field_agent_json_extraction():
    result = FieldAgentJSONExtractor("data/samples/field_agents/submissions.json").extract()

    assert result.record_count == 2
    assert result.records[0].payload["agent_id"] == "AGT-001"


def test_missing_csv_file_raises_error():
    with pytest.raises(SourceDataError):
        MeterCSVExtractor("missing.csv").extract()


def test_missing_json_file_raises_error():
    with pytest.raises(SourceDataError):
        FieldAgentJSONExtractor("missing.json").extract()
