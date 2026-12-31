SELECT
    f.reading_key,
    m.meter_id,
    m.region,
    d.calendar_date,
    f.reading_timestamp,
    f.consumption_kwh,
    f.source_extraction_id,
    f.loaded_at
FROM {{ source('warehouse', 'fact_meter_reading') }} f
JOIN {{ source('warehouse', 'dim_meter') }} m
    ON f.meter_key = m.meter_key
JOIN {{ source('warehouse', 'dim_date') }} d
    ON f.date_key = d.date_key
