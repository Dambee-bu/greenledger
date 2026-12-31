# GreenLedger

GreenLedger is a data engineering project that takes energy meter readings from raw files to a reporting dashboard. It validates the data, keeps a copy of what arrived, loads a PostgreSQL warehouse, builds summary models with dbt and runs the whole thing daily with Airflow.

> **About the data:** the meter readings are sample data for demonstration, mostly synthetic. They are not real customer consumption records.

## The problem

Energy readings arrive from different places, such as smart meters and field agents. Before anyone can report on them, someone has to check them, avoid counting the same reading twice and put them in a shape that is easy to query. GreenLedger automates that work.

## How it works

```mermaid
flowchart LR
    CSV[Smart meter CSV] --> V[Validate]
    JSON[Field agent JSON] --> V
    V -- rejected --> Q[Quarantine]
    V --> B[Bronze files]
    B -. optional .-> S3[(AWS S3)]
    V -- meter data --> S[Silver files]
    S --> W[(PostgreSQL warehouse)]
    W --> D[dbt models]
    W --> P[Power BI]
```

Airflow runs two steps every day at 02:00 UTC: ingestion, then `dbt build`. If ingestion fails, dbt does not run.

Field-agent submissions are validated and stored in Bronze, but are **not yet loaded into the warehouse**.

## Built with

Python, SQLAlchemy, PostgreSQL 16, dbt, Apache Airflow 2.10, AWS S3, Docker Compose, Power BI, pytest, Ruff and GitHub Actions.

## Getting started

These commands are for Windows PowerShell. You need Docker Desktop.

**1. Configure**

```powershell
git clone https://github.com/Dambee-bu/greenledger
cd greenledger
Copy-Item .env.example .env
```

In `.env`, set:

| Setting | Value |
|---|---|
| `DB_PORT` | `5433` (the example file says 5432) |
| `DB_PASSWORD` | a password of your choice |
| `AIRFLOW_SECRET_KEY` | any long random string (add this line) |

To archive to S3, also set `S3_ENABLED=true`, `S3_BUCKET_NAME` and `S3_REGION`, and sign in with `aws configure`.

**2. Start the database and create the tables**

```powershell
docker compose up -d --wait postgres
$files = "warehouse/schema.sql", "ingestion_audit.sql", "warehouse/powerbi_views.sql"
foreach ($f in $files) {
    docker compose cp "infrastructure/postgres/$f" postgres:/tmp/setup.sql
    docker compose exec postgres psql -v ON_ERROR_STOP=1 -U greenledger -d greenledger -f /tmp/setup.sql
}
```

**3. Start Airflow**

```powershell
docker compose up -d --build
```

Open http://localhost:8080 and sign in with `admin` / `admin` (for local use only). Turn on `greenledger_energy_pipeline`, then press the play button to run it.

## Tests

You need Python 3.14.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
ruff check src tests
pytest tests -v
```

GitHub Actions runs Ruff and pytest on each push to `main`, `master` or `develop`, and on pull requests to them. It does not test Airflow, dbt or the database.

## Power BI

The report is in `powerbi/GreenLedger_Energy_Analytics.pbix` and has two pages, **Energy Overview** and **Meter Details**. It connects to `localhost:5433`, database `greenledger`.

## Project layout

```
airflow/          DAG and Airflow image
data/samples/     sample input files
dbt/              models and data tests
docs/             design notes and troubleshooting
infrastructure/   database scripts
powerbi/          report
sql/              example analysis queries
src/greenledger/  pipeline code
tests/            unit tests
```

## Known limitations

- A change to an existing meter's region is not recorded. The warehouse has columns for history (SCD Type 2), but the loader keeps using the old version.
- Corrected consumption values for an existing reading are ignored.
- Field-agent readings stop at Bronze.
- Each run creates new Bronze and Silver files, and new S3 objects when archiving is on.
- The input file paths are fixed, so every run processes the same sample files.
- There are no failure alerts, and no automated tests for the warehouse loader.

## More detail

- [Design notes](docs/architecture.md)
- [Running and troubleshooting](docs/operations.md)
