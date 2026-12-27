-- 1. Daily energy consumption by region
SELECT
    d.calendar_date,
    m.region,
    SUM(f.consumption_kwh) AS total_consumption_kwh,
    COUNT(*) AS reading_count
FROM warehouse.fact_meter_reading f
JOIN warehouse.dim_date d ON d.date_key = f.date_key
JOIN warehouse.dim_meter m ON m.meter_key = f.meter_key
GROUP BY d.calendar_date, m.region
ORDER BY d.calendar_date, m.region;


-- 2. Monthly consumption by region
SELECT
    d.year,
    d.month,
    d.month_name,
    m.region,
    SUM(f.consumption_kwh) AS total_consumption_kwh
FROM warehouse.fact_meter_reading f
JOIN warehouse.dim_date d ON d.date_key = f.date_key
JOIN warehouse.dim_meter m ON m.meter_key = f.meter_key
GROUP BY d.year, d.month, d.month_name, m.region
ORDER BY d.year, d.month, m.region;


-- 3. Highest-consuming meters
SELECT
    m.meter_id,
    m.region,
    SUM(f.consumption_kwh) AS total_consumption_kwh,
    COUNT(*) AS reading_count
FROM warehouse.fact_meter_reading f
JOIN warehouse.dim_meter m ON m.meter_key = f.meter_key
GROUP BY m.meter_id, m.region
ORDER BY total_consumption_kwh DESC
LIMIT 20;


-- 4. Seven-day rolling consumption
SELECT
    m.region,
    d.calendar_date,
    SUM(f.consumption_kwh) AS daily_consumption,
    SUM(SUM(f.consumption_kwh)) OVER (
        PARTITION BY m.region
        ORDER BY d.calendar_date
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS rolling_7_day_consumption
FROM warehouse.fact_meter_reading f
JOIN warehouse.dim_date d ON d.date_key = f.date_key
JOIN warehouse.dim_meter m ON m.meter_key = f.meter_key
GROUP BY m.region, d.calendar_date
ORDER BY m.region, d.calendar_date;
