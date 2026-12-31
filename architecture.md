# Design notes

## Sources

| Source | File | Fields |
|---|---|---|
| Smart meters | `data/samples/meters/meter_readings.csv` | `meter_id`, `reading_timestamp`, `consumption_kwh`, `region` |
| Field agents | `data/samples/field_agents/submissions.json` | `agent_id`, `submission_id`, `submitted_at`, `readings` |

The meter sample has 9,130 rows covering 30 meters in 5 regions during 2026.

## Data quality

- A file with missing columns, or a CSV row with a missing value, stops the run.
- Meter readings need a non-negative consumption value and a timestamp with a time zone. Readings with the same meter and timestamp text are all rejected.
- Field submissions need a time zone on `submitted_at`, a list of readings and a unique `submission_id`.
- Records that fail these checks are written to `data/quarantine/` with the reason. The rest carry on.

## Layers

| Layer | Where | What it holds |
|---|---|---|
| Bronze | `data/bronze/` | Records that passed validation, as JSON lines |
| Silver | `data/silver/` | Meter readings with UTC timestamps and duplicates removed |
| Warehouse | `warehouse` schema | Dimensions and facts |
| Analytics | `analytics` schema | dbt models |

## Warehouse

- `fact_meter_reading`: one row per meter version and timestamp.
- `dim_meter`: meter and region, with `valid_from`, `valid_to` and `is_current`.
- `dim_date`: calendar attributes.

`dim_meter` is designed for SCD Type 2, but a later region change for a known meter is not currently detected. The sample data has no region changes.

## Rerunning

The fact table has a unique constraint on `(meter_key, reading_timestamp)`, and the loader skips conflicts. Loading the same file again adds no fact rows. This applies to the warehouse only: files and audit rows are added on every run.

## dbt

- `stg_meter_readings` (view) joins the fact table to its dimensions.
- `mart_monthly_energy` (table) summarises consumption by region and month.

Tests check for required values, unique reading keys, and one mart row per region and month.

## Failures and monitoring

Each source gets a row in `metadata.ingestion_runs` with its status and any error. Airflow retries a failed task twice, five minutes apart. The repository also has health-check and metrics modules, which the pipeline does not call yet.
