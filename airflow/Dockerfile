FROM apache/airflow:2.10.5-python3.12
USER airflow
RUN python -m venv /home/airflow/dbt_venv && /home/airflow/dbt_venv/bin/pip install --no-cache-dir dbt-postgres
RUN python -m venv /home/airflow/gx_venv && /home/airflow/gx_venv/bin/pip install --no-cache-dir great_expectations sqlalchemy psycopg2-binary pandas
