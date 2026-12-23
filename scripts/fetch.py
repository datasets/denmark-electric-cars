"""Download new car registrations from Statistics Denmark's StatBank, table BIL53.
    python3 scripts/fetch.py        (standard library only, no key)

Writes archive/national.csv (by month, buyer and fuel), archive/municipalities.csv (electric and all cars), archive/regions.json and archive/sources.json.
"""
import datetime, hashlib, json, pathlib, time, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets)"
API = "https://api.statbank.dk/v1"
CARS = "BILTYPE=4000101002"  # passenger cars
FILES = {
    "national.csv": f"{API}/data/BIL53/CSV?lang=en&valuePresentation=Code&OMR%C3%85DE=000&{CARS}&BRUG=*&DRIV=*&Tid=*",
    "municipalities.csv": f"{API}/data/BIL53/CSV?lang=en&valuePresentation=Code&OMR%C3%85DE=*&{CARS}&BRUG=1000,1100&DRIV=20200,20225&Tid=*",
}


def get(url):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=240) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(10 * attempt)


ARCHIVE.mkdir(exist_ok=True)
info = json.loads(get(f"{API}/tableinfo/BIL53?lang=en"))
regions = next(v for v in info["variables"] if v["id"] == "OMRÅDE")["values"]
(ARCHIVE / "regions.json").write_text(json.dumps({r["id"]: r["text"] for r in regions}, indent=1, ensure_ascii=False) + "\n")
files = []
for name, url in FILES.items():
    body = get(url)
    if not body.lstrip(b"\xef\xbb\xbf").startswith("OMRÅDE;BILTYPE;BRUG;DRIV;TID;INDHOLD".encode()):
        raise SystemExit(f"fetch: {name} is not the expected CSV")
    (ARCHIVE / name).write_bytes(body)
    files.append({"name": name, "url": url, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()})
(ARCHIVE / "sources.json").write_text(json.dumps({"retrieved": datetime.date.today().isoformat(), "userAgent": UA,
    "tableUpdated": info["updated"], "files": files}, indent=2) + "\n")
print([(f["name"], f["bytes"]) for f in files], "updated", info["updated"])
