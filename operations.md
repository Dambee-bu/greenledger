# Running and troubleshooting

## Run ingestion by hand

```powershell
docker compose exec airflow-scheduler bash -c "cd /opt/airflow/greenledger && python -m greenledger.ingestion.runner"
```

## Check the results

```powershell
docker compose exec postgres psql -U greenledger -d greenledger -c "SELECT COUNT(*), SUM(consumption_kwh) FROM warehouse.fact_meter_reading;"
docker compose exec postgres psql -U greenledger -d greenledger -c "SELECT source_name, status, records_extracted, started_at FROM metadata.ingestion_runs ORDER BY started_at DESC LIMIT 5;"
```

## Common problems

**The DAG does nothing.** Check that its switch is on.

**A task is red or yellow.** Click its square, then **Logs**, and look for the first `Traceback`.

**`Can't load plugin: sqlalchemy.dialects:postgresql.psycopg`.** Airflow uses SQLAlchemy 1.4. `config.py` chooses the `psycopg2` driver in that case, so make sure you have the latest code.

**S3 upload fails.** Check the three `S3_` settings in `.env`. The scheduler reads your AWS sign-in from `%USERPROFILE%\.aws`. On macOS or Linux, change that volume path in `docker-compose.yml`.

## A note on the Airflow image

In `airflow/Dockerfile`, version limits such as `sqlalchemy>=2.0` are not quoted, so the shell reads `>` as a redirect and ignores the limit. That is why SQLAlchemy stays at 1.4. Do not simply add quotes: upgrading SQLAlchemy would break Airflow 2.10.

## Stopping

`docker compose down` stops the services and keeps the data. Adding `-v` deletes the databases.
