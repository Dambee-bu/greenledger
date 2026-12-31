SELECT
    region,
    consumption_month,
    COUNT(*) AS duplicate_count
FROM {{ ref('mart_monthly_energy') }}
GROUP BY region, consumption_month
HAVING COUNT(*) > 1
