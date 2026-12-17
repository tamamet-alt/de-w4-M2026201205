import json
import logging
import random
import sys
import time

import requests

from common import API_URL, BRONZE_DIR, setup_logging

log = logging.getLogger("extract")
RETRYABLE = {429, 500, 502, 503, 504}


def get_with_retry(url, params=None, max_tries=6, base_delay=1.0):
    for attempt in range(1, max_tries + 1):
        try:
            r = requests.get(url, params=params, timeout=10)
            log.info("REQUEST params=%s status=%s attempt=%d", params, r.status_code, attempt)
            if r.status_code not in RETRYABLE:
                r.raise_for_status()  # 400/404/401/403 -> dərhal istisna, təkrar yoxdur
                return r.json()
            if r.status_code == 429:
                wait = float(r.headers.get("Retry-After", base_delay * 2 ** (attempt - 1)))
            else:
                wait = base_delay * 2 ** (attempt - 1)
        except (requests.ConnectionError, requests.Timeout) as e:
            log.warning("REQUEST params=%s status=NETWORK_ERROR attempt=%d error=%s", params, attempt, e)
            wait = base_delay * 2 ** (attempt - 1)
        if attempt == max_tries:
            break
        wait += random.uniform(0, 1)  # jitter
        log.warning("WAIT %.2f san (attempt %d/%d)", wait, attempt, max_tries)
        time.sleep(wait)
    raise RuntimeError(f"{max_tries} cəhddən sonra uğursuz: {params}")


def fetch_pages(day, per_page=20):
    out = BRONZE_DIR / day
    out.mkdir(parents=True, exist_ok=True)
    page = 1
    while True:
        data = get_with_retry(API_URL, params={"date": day, "page": page, "per_page": per_page})
        items = data["items"]
        if not items:
            break
        (out / f"page_{page}.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        log.info("Səhifə %d bronze-a yazıldı: %d sətir", page, len(items))
        yield from items
        page += 1


def extract(day):
    log.info("Extract başladı: day=%s", day)
    n = sum(1 for _ in fetch_pages(day))
    log.info("Extract bitdi: day=%s sətir=%d", day, n)
    return str(BRONZE_DIR / day)


if __name__ == "__main__":
    setup_logging()
    extract(sys.argv[1])
