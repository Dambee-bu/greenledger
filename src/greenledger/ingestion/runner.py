import json
import logging
from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import create_engine

from greenledger.cloud.s3 import S3Archive
from greenledger.core.config import get_settings
from greenledger.core.logging import configure_logging
from greenledger.ingestion.extractors.field_agent_json import (
    FieldAgentJSONExtractor,
)
from greenledger.ingestion.extractors.meter_csv import MeterCSVExtractor
from greenledger.quality.quarantine.writer import QuarantineWriter
from greenledger.quality.validators import RecordValidator
from greenledger.storage.audit import IngestionAuditLogger
from greenledger.storage.bronze.writer import BronzeWriter
from greenledger.transformations.pipeline import SilverPipeline
from greenledger.warehouse.loader import WarehouseLoader

logger = logging.getLogger(__name__)


def run_ingestion():
    settings = get_settings()
    s3_archive = None

    if settings.s3_enabled:
        if not settings.s3_bucket_name.strip():
            raise ValueError("S3 is enabled but S3_BUCKET_NAME is empty")

        s3_archive = S3Archive(
            bucket_name=settings.s3_bucket_name,
            region_name=settings.s3_region,
        )
    engine = create_engine(settings.database_url)
    audit = IngestionAuditLogger(engine)
    bronze_writer = BronzeWriter()
    quarantine_writer = QuarantineWriter()
    silver_pipeline = SilverPipeline()
    warehouse_loader = WarehouseLoader(engine)

    extractors = [
        MeterCSVExtractor("data/samples/meters/meter_readings.csv"),
        FieldAgentJSONExtractor("data/samples/field_agents/submissions.json"),
    ]

    results = []

    try:
        for extractor in extractors:
            run_id = uuid4()
            started_at = datetime.now(UTC)

            audit.start_run(run_id, extractor.source_name, started_at)

            try:
                result = extractor.extract(run_id)

                source_records = [
                    record.payload for record in result.records
                ]

                report = RecordValidator(
                    extractor.source_name
                ).validate(source_records)

                quarantine_path = quarantine_writer.write(
                    extractor.source_name,
                    run_id,
                    source_records,
                    report,
                )

                invalid_indexes = {
                    issue.record_index
                    for issue in report.issues
                    if issue.severity == "ERROR"
                }

                valid_records = [
                    record
                    for index, record in enumerate(result.records)
                    if index not in invalid_indexes
                ]

                logger.info(
                    "%s quality results: %d valid, %d invalid",
                    extractor.source_name,
                    report.valid_records,
                    report.invalid_records,
                )

                if not report.passed:
                    logger.warning(
                        "%s produced quarantined records: %s",
                        extractor.source_name,
                        quarantine_path,
                    )

                if valid_records:
                    result.records = valid_records
                    bronze_path = bronze_writer.write(result)
                    if s3_archive:
                        object_key = (
                            f"{settings.s3_prefix.strip('/')}/"
                            f"{extractor.source_name}/"
                            f"{bronze_path.name}"
                        )

                        s3_uri = s3_archive.upload_file(
                            bronze_path,
                            object_key,
                        )

                        logger.info("Bronze file archived to %s", s3_uri)

                    if extractor.source_name == "smart_meter_csv":
                        silver_result = silver_pipeline.transform_meters(
                            [record.payload for record in valid_records],
                            run_id,
                        )

                        with open(
                            silver_result.output_path,
                            encoding="utf-8",
                        ) as silver_file:
                            silver_records = [
                                json.loads(line)
                                for line in silver_file
                                if line.strip()
                            ]

                        loaded = warehouse_loader.load_records(
                            silver_records,
                            run_id,
                        )

                        logger.info(
                            "Silver transformation: %d output, %d rejected",
                            silver_result.output_records,
                            silver_result.rejected_records,
                        )
                        logger.info(
                            "Warehouse load: %d new fact records",
                            loaded,
                        )
                else:
                    bronze_path = None

                audit.complete_run(result, bronze_path)
                results.append(result)

            except Exception as exc:
                audit.fail_run(run_id, str(exc))
                logger.exception(
                    "Pipeline failed for %s", extractor.source_name
                )
                raise

        return results

    finally:
        engine.dispose()


if __name__ == "__main__":
    configure_logging()
    results = run_ingestion()

    print("\nINGESTION SUMMARY")
    print("-----------------")

    for result in results:
        print(f"{result.source_name}: {result.record_count} valid records")

    print(f"Total valid records: {sum(r.record_count for r in results)}")

