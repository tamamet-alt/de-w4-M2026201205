import json
import logging
import sys
from pathlib import Path

import pandas as pd

from common import setup_logging

log = logging.getLogger("transform")
SILVER_DIR = Path("silver")
GOLD_DIR = Path("gold")
PM25_LIMIT = 35


def transform(bronze_dir, day):
    files = sorted(Path(bronze_dir).glob("page_*.json"), key=lambda p: int(p.stem.split("_")[1]))
    rows = []
    for f in files:
        rows.extend(json.loads(f.read_text(encoding="utf-8"))["items"])
    df = pd.DataFrame(rows)
    n_in = len(df)

    # silver: düzgün tiplər, dublikat və boş açarların silinməsi
    df["ts"] = pd.to_datetime(df["ts"])
    df["temp_c"] = df["temp_c"].astype("float64")
    df["pm25"] = df["pm25"].astype("float64")
    df = df.dropna(subset=["sensor", "ts"]).drop_duplicates(subset=["sensor", "ts"])
    n_out = len(df)
    log.info("Transform silver: %d sətir giriş, %d sətir çıxış, %d atıldı", n_in, n_out, n_in - n_out)
    if n_out == 0:
        raise ValueError("validate: silver boşdur")

    silver_path = SILVER_DIR / day / "readings.parquet"
    silver_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(silver_path, index=False)

    # gold: sensor və gün üzrə aqreqat
    df["day"] = df["ts"].dt.strftime("%Y-%m-%d")
    gold = df.groupby(["sensor", "day"], as_index=False).agg(
        avg_temp_c=("temp_c", "mean"),
        max_pm25=("pm25", "max"),
        hours_pm25_over_35=("pm25", lambda s: int((s > PM25_LIMIT).sum())),
    )
    gold["avg_temp_c"] = gold["avg_temp_c"].round(2)
    log.info("Transform gold: %d sətir (sensor x gün)", len(gold))

    gold_path = GOLD_DIR / day / "daily.parquet"
    gold_path.parent.mkdir(parents=True, exist_ok=True)
    gold.to_parquet(gold_path, index=False)
    return str(silver_path), str(gold_path)


if __name__ == "__main__":
    setup_logging()
    d = sys.argv[1]
    transform(Path("bronze") / d, d)
