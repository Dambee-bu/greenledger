from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator


def run_greenledger_ingestion():
    from greenledger.ingestion.runner import run_ingestion
    run_ingestion()


default_args = {
    "owner": "greenledger",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}


with DAG(
    dag_id="greenledger_energy_pipeline",
    default_args=default_args,
    description="Energy data ingestion and dbt transformation",
    start_date=datetime(2026, 1, 1),
    schedule="0 2 * * *",
    catchup=False,
    max_active_runs=1,
    tags=["greenledger", "energy", "data-engineering"],
) as dag:

    ingestion = PythonOperator(
        task_id="ingest_and_validate",
        python_callable=run_greenledger_ingestion,
    )

    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command="cd /opt/greenledger/dbt && dbt build --profiles-dir .",
    )

    ingestion >> dbt_build
