CREATE SCHEMA IF NOT EXISTS warehouse;

CREATE TABLE IF NOT EXISTS warehouse.dim_date (
    date_key INTEGER PRIMARY KEY,
    calendar_date DATE NOT NULL UNIQUE,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    month INTEGER NOT NULL,
    month_name VARCHAR(20) NOT NULL,
    day_of_month INTEGER NOT NULL,
    day_of_week INTEGER NOT NULL,
    is_weekend BOOLEAN NOT NULL
);

CREATE TABLE IF NOT EXISTS warehouse.dim_meter (
    meter_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    meter_id VARCHAR(100) NOT NULL,
    region VARCHAR(150) NOT NULL,
    valid_from TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    valid_to TIMESTAMPTZ,
    is_current BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT dim_meter_valid_dates
        CHECK (valid_to IS NULL OR valid_to > valid_from)
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_dim_meter_current
ON warehouse.dim_meter (meter_id)
WHERE is_current = TRUE;

CREATE TABLE IF NOT EXISTS warehouse.fact_meter_reading (
    reading_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    meter_key BIGINT NOT NULL REFERENCES warehouse.dim_meter(meter_key),
    date_key INTEGER NOT NULL REFERENCES warehouse.dim_date(date_key),
    reading_timestamp TIMESTAMPTZ NOT NULL,
    consumption_kwh NUMERIC(14, 4) NOT NULL CHECK (consumption_kwh >= 0),
    source_extraction_id UUID NOT NULL,
    loaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_meter_reading UNIQUE (meter_key, reading_timestamp)
);

CREATE INDEX IF NOT EXISTS idx_fact_meter_date
ON warehouse.fact_meter_reading(date_key);

CREATE INDEX IF NOT EXISTS idx_fact_meter_meter
ON warehouse.fact_meter_reading(meter_key);

CREATE INDEX IF NOT EXISTS idx_fact_meter_timestamp
ON warehouse.fact_meter_reading(reading_timestamp);
