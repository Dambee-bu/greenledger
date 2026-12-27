CREATE TABLE IF NOT EXISTS metadata.ingestion_runs (
    extraction_id UUID PRIMARY KEY,
    source_name VARCHAR(100) NOT NULL,
    status VARCHAR(20) NOT NULL
        CHECK (status IN ('RUNNING', 'SUCCESS', 'FAILED')),
    records_extracted INTEGER NOT NULL DEFAULT 0
        CHECK (records_extracted >= 0),
    started_at TIMESTAMPTZ NOT NULL,
    completed_at TIMESTAMPTZ,
    output_path TEXT,
    error_message TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_ingestion_runs_source
    ON metadata.ingestion_runs(source_name);

CREATE INDEX IF NOT EXISTS idx_ingestion_runs_status
    ON metadata.ingestion_runs(status);

CREATE INDEX IF NOT EXISTS idx_ingestion_runs_started
    ON metadata.ingestion_runs(started_at DESC);
