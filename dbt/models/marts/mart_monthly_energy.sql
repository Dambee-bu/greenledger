SELECT
    region,
    DATE_TRUNC('month', calendar_date)::DATE AS consumption_month,
    SUM(consumption_kwh) AS total_consumption_kwh,
    COUNT(*) AS total_readings,
    COUNT(DISTINCT meter_id) AS active_meters,
    AVG(consumption_kwh) AS average_consumption_kwh
FROM {{ ref('stg_meter_readings') }}
GROUP BY
    region,
    DATE_TRUNC('month', calendar_date)::DATE
