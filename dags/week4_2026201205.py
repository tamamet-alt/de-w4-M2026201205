import os
import sys
from datetime import datetime, timedelta

from airflow.sdk import dag, task

PROJECT = "/mnt/c/Users/xelil/Documents/de-w4-M2026201205"
sys.path.insert(0, PROJECT + "/src")


def _prepare():
    os.chdir(PROJECT)
    from common import setup_logging
    setup_logging()


@dag(
    dag_id="week4_2026201205",
    schedule="@daily",
    start_date=datetime(2026, 11, 1),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 3, "retry_delay": timedelta(seconds=30)},
    tags=["week4", "2026201205"],
)
def week4_2026201205():
    @task
    def extract(ds=None) -> str:
        _prepare()
        from extract import extract as run_extract
        return run_extract(ds)

    @task
    def transform(bronze_dir: str, ds=None) -> str:
        _prepare()
        from transform import transform as run_transform
        _, gold_path = run_transform(bronze_dir, ds)
        return gold_path

    @task
    def load(gold_path: str, ds=None) -> None:
        _prepare()
        from load import load as run_load
        run_load(gold_path, ds)

    load(transform(extract()))


week4_2026201205()
