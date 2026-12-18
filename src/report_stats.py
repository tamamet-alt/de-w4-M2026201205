import re
import shutil
from pathlib import Path

print("1) log oxunur...", flush=True)
lines = Path("logs/pipeline.log").read_text(encoding="utf-8").splitlines()
status, waits, total = {}, [], 0
for ln in lines:
    m = re.search(r"REQUEST .* status=(\S+) attempt=(\d+)", ln)
    if m:
        total += 1
        status[m.group(1)] = status.get(m.group(1), 0) + 1
    w = re.search(r"WAIT ([\d.]+) san", ln)
    if w:
        waits.append(float(w.group(1)))

print("Cəmi sorğu:", total, flush=True)
for k in sorted(status):
    print(f"  status {k}: {status[k]}", flush=True)
print("Təkrar cəhd (WAIT sayı):", len(waits), flush=True)
print("Ən uzun gözləmə (san):", max(waits) if waits else 0, flush=True)

print("2) baza surəti çıxarılır...", flush=True)
shutil.copyfile("warehouse.duckdb", "warehouse_copy.duckdb")
import duckdb
print("3) baza oxunur...", flush=True)
con = duckdb.connect("warehouse_copy.duckdb", read_only=True)
print("gold_daily sətir sayı:", con.execute("SELECT COUNT(*) FROM gold_daily").fetchone()[0], flush=True)
print("Ən yüksək max_pm25:", con.execute("SELECT sensor, day, max_pm25 FROM gold_daily ORDER BY max_pm25 DESC LIMIT 1").fetchall(), flush=True)
print("PM2.5>35 olan ən çox saat:", con.execute("SELECT sensor, day, hours_pm25_over_35 FROM gold_daily ORDER BY hours_pm25_over_35 DESC, max_pm25 DESC LIMIT 1").fetchall(), flush=True)
con.close()
