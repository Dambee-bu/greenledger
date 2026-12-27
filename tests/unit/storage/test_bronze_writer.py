import json

from greenledger.ingestion.models import ExtractionResult, IngestionRecord
from greenledger.storage.bronze.writer import BronzeWriter


def test_bronze_writer_persists_extraction(tmp_path):
    record = IngestionRecord(
        source_name="smart_meter_csv",
        payload={"meter_id": "MTR-001", "consumption_kwh": 14.75},
    )

    result = ExtractionResult(
        source_name="smart_meter_csv",
        started_at=record.extracted_at,
        completed_at=record.extracted_at,
        records=[record],
    )

    output = BronzeWriter(tmp_path).write(result)

    assert output.exists()

    stored_record = json.loads(output.read_text(encoding="utf-8"))

    assert stored_record["payload"]["meter_id"] == "MTR-001"
    assert stored_record["payload"]["consumption_kwh"] == 14.75
