"""Download ephemeris data for offline extended-object calculations."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen
import hashlib
import json
import time
from minor_objects import NUMBERED, EPHE_DIR

UPSTREAM = "https://raw.githubusercontent.com/aloistr/swisseph/7311318f62f59e7b91d2021415d80cbcd86579e0/ephe"
MIRROR = "https://ephe.scryr.io/ephe"

def download(path, urls):
    target = EPHE_DIR / path
    target.parent.mkdir(parents=True, exist_ok=True)
    errors = []
    for url in urls:
        for attempt in range(2):
            try:
                if target.exists() and target.stat().st_size > 1000:
                    return {"path": path, "source": url, "sha256": hashlib.sha256(target.read_bytes()).hexdigest()}
                with urlopen(Request(url, headers={"User-Agent": "WesternAstrologyCalculator/3.1"}), timeout=60) as response:
                    payload = response.read(20_000_001)
                if not 1000 < len(payload) < 20_000_001 or b"<html" in payload[:500].lower():
                    raise ValueError("Invalid ephemeris file response")
                target.write_bytes(payload)
                print("Downloaded", path, flush=True)
                return {"path": path, "source": url, "sha256": hashlib.sha256(payload).hexdigest()}
            except Exception as exc:
                errors.append(f"{url}: {exc}")
                time.sleep(attempt + 1)
    raise RuntimeError(f"{path}: " + "; ".join(errors))

def download_job(job):
    path, urls, fallback = job
    try:
        return download(path, urls)
    except RuntimeError:
        if fallback is None:
            raise
        print("Long file unavailable; trying short file:", fallback, flush=True)
        return download(fallback, [f"{MIRROR}/{fallback}"])

def main():
    jobs = []
    # 600-year main ephemeris blocks, covering the application's date range.
    for prefix in ("seas", "sepl", "semo"):
        for block in ("06", "12", "18"):
            name = f"{prefix}_{block}.se1"
            jobs.append((name, [f"{UPSTREAM}/{name}"], None))
    for number in NUMBERED.values():
        stem = f"se{number:05d}" if number < 100000 else f"s{number}"
        path = f"ast{number // 1000}/{stem}.se1"
        short = f"ast{number // 1000}/{stem}s.se1"
        jobs.append((path, [f"{MIRROR}/{path}"], short))
    with ThreadPoolExecutor(max_workers=6) as pool:
        records = list(pool.map(download_job, jobs))
    (EPHE_DIR / "manifest.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {len(records)} ephemeris files.")

if __name__ == "__main__":
    main()
