"""REST API ingestion with pagination, retries and validation."""
import logging, time
import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

def fetch_page(url, params, retries=3):
    for attempt in range(retries):
        try:
            r = requests.get(url, params=params, timeout=30)
            r.raise_for_status()
            return r.json()
        except requests.RequestException as e:
            log.warning("Attempt %s failed: %s", attempt + 1, e)
            time.sleep(2 ** attempt)
    raise RuntimeError(f"Failed to fetch {url} after {retries} retries")

def fetch_all(base_url, page_size=100):
    page, records = 1, []
    while True:
        data = fetch_page(base_url, {"page": page, "page_size": page_size})
        batch = data.get("results", [])
        if not batch:
            break
        records.extend(batch)
        log.info("Page %s: %s records", page, len(batch))
        page += 1
    return records

def validate(records, required_fields):
    clean, rejected = [], 0
    for r in records:
        if all(r.get(f) is not None for f in required_fields):
            clean.append(r)
        else:
            rejected += 1
    log.info("Valid: %s, rejected: %s", len(clean), rejected)
    return clean
