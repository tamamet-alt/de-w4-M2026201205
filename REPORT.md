# Həftə 4 hesabatı: etibarsız API-dən idempotent pipeline

Tələbə ID: 2026201205 · Qrup: M656a · Şəhər: Lənkəran · Sensorlar: S21-1, S21-2, S21-3, S21-4 (4 sensor)

## 1. API-nin kəşfi
- Bir günün datası 4 sensor x 24 saat = 96 sətirdir. `per_page=20` ilə 5 səhifə var (20+20+20+20+16). 6-cı səhifə boş `items` qaytarır və səhifələmə orada dayanır.
- Gördüyüm status kodları: 200, 429 (`Retry-After: 2` başlığı ilə), 503.
- Ekran görüntüləri: `screenshots/01_api.png`, `screenshots/01_server.png`.

## 2. Pipeline
- `src/extract.py`: timeout 10 san, status koduna görə qərar, eksponensial backoff + jitter, `Retry-After` başlığına hörmət, bütün səhifələr generatorla oxunur, xam cavablar `bronze/<tarix>/page_<n>.json` kimi saxlanır (`screenshots/02_extract.png`).
- `src/transform.py`: silver qatı Parquet (düzgün tiplər, dublikat atılması), gold qatı hər sensor və gün üçün orta temperatur, maksimum PM2.5 və PM2.5 > 35 olan saatların sayı (`screenshots/03_transform.png`).
- `src/load.py`: DuckDB-də `gold_daily` cədvəlinə `(sensor, day)` açarı ilə `INSERT ... ON CONFLICT DO UPDATE` (upsert).
- İdempotentlik sübutu: eyni gün (2026-11-03) iki dəfə yükləndi, `COUNT(*)` 0 -> 4, sonra 4 -> 4 oldu və dəyişmədi (`screenshots/04_idempotent.png`).

## 3. Airflow
- DAG adı: `week4_2026201205` (`dags/week4_2026201205.py`), TaskFlow API, tasklar `extract -> transform -> load`, `retries=3`, hər task öz gününü `ds` ilə emal edir, tasklar arasında yalnız fayl yolu ötürülür.
- Airflow 3.4.0 Windows-da işləmədiyi üçün WSL (Ubuntu) daxilində Python 3.11 mühitində quruldu.
- Backfill: 2026-11-01 – 2026-11-07, 7 run, hamısı Success. Qraf: `screenshots/05_graph.png`, runlar: `screenshots/06_runs.png`, `load` taskının logu: `screenshots/07_task_log.png`.
- Qeyd: 2026-11-03 üçün əvvəl `airflow dags test` ilə manual run yaranmışdı, onu silib həmin günü ayrıca backfill etdim ki, 7 backfill run olsun. `load` idempotent olduğu üçün təkrar emal nəticəni dəyişmədi.

## 4. Logdan rəqəmlər (`logs/pipeline.log`)
Qeyd: log faylı bütün işə salmaları əhatə edir (Windows-da ilk extract, `airflow dags test`, backfill və Airflow-un özünün yaratdığı 2026-12-18 run-ı), yalnız backfill deyil.

- Log-da `REQUEST` olan sətir: 77. Bunlardan 76-sı tam oxunur: 59 x 200, 6 x 429, 11 x 503.
- Təkrar cəhd (`attempt` > 1 olan sorğu): 18. Log-da oxunan `WAIT` sətri: 16.
- Ən uzun gözləmə: 4.01 san.
- Sayların uyğunsuzluğunun səbəbi: backfill günləri paralel işlədi (hamısının start vaxtı eyni idi) və iki run eyni `pipeline.log` faylına yazdı. Log-un 184-cü sətri sözün ortasında kəsilib və arxasınca başqa run-ın sətri yapışıb (`REQUEST params={'date': '2026-11-02', 'pa` + `Səhifə 3 bronze-a yazıldı`). Buna görə 77 sətirdən biri oxunmur. Rəqəmləri "düzəltmədim", logda olduğu kimi yazdım.

## 5. Gold nəticələri (2026-11-01 – 2026-11-07)
- `gold_daily` cədvəlində bu dövr üçün 28 sətir var (4 sensor x 7 gün). Cədvəldə 2026-12-18 üçün də 4 sətir var, çünki scheduler həmin günün run-ını özü yaratdı. Hesabata daxil etmədim.
- PM2.5 maksimumu ən yüksək olan sensor və gün: S21-4, 2026-11-07, 59.4 (həmin gün orta temperatur 11.44).
- PM2.5 > 35 olan ən çox saat: 10 saat. Bu nəticə S21-4 üçün iki gündə bərabərdir (2026-11-04 və 2026-11-07). Bərabərlikdə daha yüksək `max_pm25` olan günü (2026-11-07) seçdim.
- Ekran görüntüləri: `screenshots/08_report_stats.png`, `screenshots/08b_log_stats.png`.

## 6. Maraqlı məsləhətlərdən sınadıqlarım
- `curl -i` ilə cavabın status kodunu və `Retry-After` başlığını gördüm.
- `airflow dags test week4_2026201205 2026-11-03` ilə bir run-ı UI olmadan terminalda icra etdim, ilk dəfə pandas çatışmadığı üçün `transform` taskında səhv tapdım.
