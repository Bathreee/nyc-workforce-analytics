from datetime import datetime
from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT = "/opt/airflow/project"
GX_PY = "/home/airflow/gx_venv/bin/python"
DBT = "/home/airflow/dbt_venv/bin/dbt"

with DAG(
    dag_id="nyc_workforce_quality",
    start_date=datetime(2026, 12, 1),
    schedule="@weekly",
    catchup=False,
    tags=["nyc", "quality"],
) as dag:
    sql_checks = BashOperator(
        task_id="sql_quality_checks",
        bash_command=f"cd {PROJECT} && {GX_PY} src/data_quality_checks.py",
    )
    gx_checks = BashOperator(
        task_id="great_expectations_checks",
        bash_command=f"cd {PROJECT} && {GX_PY} src/gx_checks.py",
    )
    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=f"cd {PROJECT}/dbt_nyc && {DBT} run --profiles-dir .",
    )
    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command=f"cd {PROJECT}/dbt_nyc && {DBT} test --profiles-dir .",
    )

    sql_checks >> gx_checks >> dbt_run >> dbt_test
