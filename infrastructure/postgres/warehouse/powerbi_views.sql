CREATE OR REPLACE VIEW warehouse.vw_powerbi_meter_readings AS
SELECT
    f.reading_key,
    m.meter_id,
    m.region,
    d.calendar_date,
    d.year,
    d.quarter,
    d.month,
    d.month_name,
    f.reading_timestamp,
    f.consumption_kwh,
    f.source_extraction_id,
    f.loaded_at
FROM warehouse.fact_meter_reading f
JOIN warehouse.dim_meter m
    ON f.meter_key = m.meter_key
JOIN warehouse.dim_date d
    ON f.date_key = d.date_key;

CREATE OR REPLACE VIEW warehouse.vw_powerbi_monthly_energy AS
SELECT
    d.year,
    d.month,
    d.month_name,
    m.region,
    SUM(f.consumption_kwh) AS total_consumption_kwh,
    COUNT(*) AS reading_count,
    COUNT(DISTINCT m.meter_id) AS active_meters,
    AVG(f.consumption_kwh) AS average_consumption_kwh
FROM warehouse.fact_meter_reading f
JOIN warehouse.dim_meter m
    ON f.meter_key = m.meter_key
JOIN warehouse.dim_date d
    ON f.date_key = d.date_key
GROUP BY
    d.year,
    d.month,
    d.month_name,
    m.region;
