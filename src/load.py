import logging
import sys
from pathlib import Path

import duckdb
import pandas as pd

from common import setup_logging

log = logging.getLogger("load")
DB_PATH = "warehouse.duckdb"


def load(gold_path, day):
    df = pd.read_parquet(gold_path)
    if df.empty:
        raise ValueError("validate: gold boşdur")
    rows = [
        (r.sensor, r.day, float(r.avg_temp_c), float(r.max_pm25), int(r.hours_pm25_over_35))
        for r in df.itertuples()
    ]
    con = duckdb.connect(DB_PATH)
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS gold_daily (
            sensor VARCHAR,
            day VARCHAR,
            avg_temp_c DOUBLE,
            max_pm25 DOUBLE,
            hours_pm25_over_35 INTEGER,
            loaded_at TIMESTAMP,
            PRIMARY KEY (sensor, day)
        )
        """
    )
    before = con.execute("SELECT COUNT(*) FROM gold_daily").fetchone()[0]
    con.executemany(
        """
        INSERT INTO gold_daily (sensor, day, avg_temp_c, max_pm25, hours_pm25_over_35, loaded_at)
        VALUES (?, ?, ?, ?, ?, now())
        ON CONFLICT (sensor, day) DO UPDATE SET
            avg_temp_c = EXCLUDED.avg_temp_c,
            max_pm25 = EXCLUDED.max_pm25,
            hours_pm25_over_35 = EXCLUDED.hours_pm25_over_35,
            loaded_at = EXCLUDED.loaded_at
        """,
        rows,
    )
    after = con.execute("SELECT COUNT(*) FROM gold_daily").fetchone()[0]
    con.close()
    log.info("Load day=%s: %d sətir upsert edildi, COUNT(*) %d -> %d", day, len(rows), before, after)
    return after


if __name__ == "__main__":
    setup_logging()
    d = sys.argv[1]
    load(Path("gold") / d / "daily.parquet", d)
