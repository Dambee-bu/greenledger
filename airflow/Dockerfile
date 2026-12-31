FROM apache/airflow:2.10.5-python3.12

RUN pip install --no-cache-dir \
    dbt-core==1.10.15 \
    dbt-postgres==1.10.0 \
    pydantic>=2.9 \
    pydantic-settings>=2.6 \
    sqlalchemy>=2.0 \
    "psycopg[binary]>=3.2" \
    python-dotenv>=1.0 \
    requests>=2.32 \
    tenacity>=9.0
