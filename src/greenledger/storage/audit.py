from uuid import UUID

from sqlalchemy import text
from sqlalchemy.engine import Engine


class IngestionAuditLogger:
    def __init__(self, engine: Engine):
        self.engine = engine

    def start_run(self, extraction_id: UUID, source_name: str, started_at):
        with self.engine.begin() as connection:
            connection.execute(
                text("""
                    INSERT INTO metadata.ingestion_runs
                    (extraction_id, source_name, status, started_at)
                    VALUES (:id, :source, 'RUNNING', :started)
                """),
                {
                    "id": extraction_id,
                    "source": source_name,
                    "started": started_at,
                },
            )

    def complete_run(self, result, output_path):
        with self.engine.begin() as connection:
            connection.execute(
                text("""
                    UPDATE metadata.ingestion_runs
                    SET status = 'SUCCESS',
                        records_extracted = :count,
                        completed_at = :completed,
                        output_path = :path
                    WHERE extraction_id = :id
                """),
                {
                    "count": result.record_count,
                    "completed": result.completed_at,
                    "path": str(output_path),
                    "id": result.extraction_id,
                },
            )

    def fail_run(self, extraction_id: UUID, error: str):
        with self.engine.begin() as connection:
            connection.execute(
                text("""
                    UPDATE metadata.ingestion_runs
                    SET status = 'FAILED',
                        completed_at = NOW(),
                        error_message = :error
                    WHERE extraction_id = :id
                """),
                {"error": error[:4000], "id": extraction_id},
            )

