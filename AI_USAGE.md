# Süni intellekt istifadəsi

Bu tapşırığı Claude (Anthropic) ilə addım-addım birlikdə etdim.

- Kod: `src/common.py`, `src/extract.py`, `src/transform.py`, `src/load.py` və `dags/week4_2026201205.py` fayllarının kodunu Claude yazıb, mən onları PowerShell/Ubuntu-da yaradıb işə saldım.
- Mühit: WSL/Ubuntu və Airflow quraşdırması, `airflow dags test`, backfill və xətaların (məsələn, Airflow mühitində `pandas`-ın olmaması) həlli Claude-un göstərişləri ilə edildi.
- Hesabat: log statistikası üçün komandaları Claude verdi, rəqəmləri mən işə salıb ekranda gördüm. `REPORT.md` və `DECISIONS.md` mətnini Claude hazırladı.
- Ekran görüntülərini, serverin işə salınmasını, Airflow UI-da backfill-i və commit/push əməliyyatlarını özüm etdim.
