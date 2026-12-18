# Qərar jurnalı

## Qərar 1: Retry sayı və gecikmə
- Seçilən: `max_tries=6`, başlanğıc gecikmə 1 san, hər cəhddə 2 qat (1, 2, 4, 8, 16 san) + 0-1 san təsadüfi jitter, 429-da `Retry-After` başlığı, timeout 10 san. 400/401/403/404 kodlarında dərhal dayanır.
- Səbəb: mənim API-min xəta ehtimalı təxminən 20%-dir (kodda `0.15 + (ID % 10)/100`). 6 cəhddə bir sorğunun hamısının uğursuz olma ehtimalı təxminən 0.2^6 (təxminən 0.006%) olur, gözləmə isə qısa qalır.
- Rədd edilən alternativ: hər dəfə sabit 2 saniyə gözləmək (jitter-siz). Səbəb: çoxlu klient eyni anda təkrar sorğu göndərəndə server yenidən yüklənir.

## Qərar 2: İdempotentlik üsulu
- Seçilən: DuckDB-də `(sensor, day)` açarı ilə upsert (`INSERT ... ON CONFLICT DO UPDATE`).
- Səbəb: açar təbii olaraq mövcuddur, eyni gün istənilən qədər təkrar işə salınanda sətir sayı dəyişmir (0 -> 4, sonra 4 -> 4 sübut etdim) və backfill təhlükəsiz olur.
- Rədd edilən alternativ: sadə `INSERT INTO` (append). Səbəb: təkrar işə salanda dublikat yaranır. Delete+insert də mümkün idi, amma upsert bir əməliyyatda və tranzaksiya riski olmadan işləyir.

## Qərar 3: Partisiyalama
- Seçilən: hər qat tarix qovluğuna bölünür: `bronze/<tarix>/page_<n>.json`, `silver/<tarix>/readings.parquet`, `gold/<tarix>/daily.parquet`. Hər Airflow run-ı yalnız öz günü (`ds`) üçün işləyir.
- Səbəb: istənilən keçmiş günü təkbaşına yenidən emal etmək olur və bronze saxlandığı üçün transformda səhv tapılsa API-yə yenidən müraciət etmək lazım olmur.
- Rədd edilən alternativ: bütün günlər üçün tək fayl və taskda `datetime.now()` istifadəsi. Səbəb: backfill zamanı səhv günü emal edər və tək faylı hissə-hissə yeniləmək çətindir.

## Qərar 4: Airflow mühiti
- Seçilən: Windows-da Docker olmadığı və Airflow Windows-da dəstəklənmədiyi üçün WSL (Ubuntu) və `uv` ilə Python 3.11 mühiti. Mock API-ni də WSL-də işlətdim ki, Airflow `localhost:8000`-ə çata bilsin.
- Rədd edilən alternativ: Docker Desktop. Səbəb: əlavə quraşdırma və resurs tələb edir, WSL daha yüngül idi.
