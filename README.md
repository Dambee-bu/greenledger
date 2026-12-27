# GreenLedger

Energy data engineering pipeline for smart meter readings
and field-agent submissions.

## Architecture

Source files
    -> Extraction
    -> Data quality validation
    -> Bronze storage
    -> Silver transformation
    -> PostgreSQL warehouse
    -> dbt analytics
    -> Airflow orchestration
    -> AWS S3 archival
    -> Power BI reporting

## Technology

Python, PostgreSQL, SQLAlchemy, dbt, Apache Airflow,
AWS S3, Docker, Pytest, Ruff, GitHub Actions and Power BI.

## Local checks

ruff check src tests
pytest tests -v

## Database

docker compose up -d postgres

## Warehouse deployment

Get-Content infrastructure\postgres\warehouse\schema.sql |
    docker compose exec -T postgres psql -U greenledger -d greenledger

Get-Content infrastructure\postgres\warehouse\powerbi_views.sql |
    docker compose exec -T postgres psql -U greenledger -d greenledger

## Power BI

See powerbi/README.md.

## Configuration

Copy .env.example to .env and configure database settings.
Never commit credentials or AWS access keys.
