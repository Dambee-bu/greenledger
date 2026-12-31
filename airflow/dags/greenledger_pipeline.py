from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT_DIR = "/opt/airflow/greenledger"

default_args = {
    "owner": "greenledger",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="greenledger_energy_pipeline",
    description="Ingest energy readings and build dbt analytics models",
    default_args=default_args,
    start_date=datetime(2026, 1, 1),
    schedule="0 2 * * *",
    catchup=False,
    max_active_runs=1,
    tags=["greenledger", "energy", "data-engineering"],
) as dag:

    ingestion = BashOperator(
        task_id="ingest_energy_data",
        bash_command=f"cd {PROJECT_DIR} && python -m greenledger.ingestion.runner",
    )

    dbt_build = BashOperator(
        task_id="build_dbt_models",
        bash_command=(
            f"cd {PROJECT_DIR} && "
            "dbt build --project-dir dbt --profiles-dir dbt"
        ),
    )

    ingestion >> dbt_build
