from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import csv
import io
import json
import re
import zipfile

import requests

ROOT = Path(__file__).resolve().parent
CATALOG = "https://elezionistorico.interno.gov.it/eligendo/opendata.php"
BASE = "https://dait.interno.gov.it/documenti/opendata/"


def acquire(entry):
    kind, year, rel, name, *_ = entry
    source = BASE + rel
    file = ROOT / "fonti-locali" / name
    for attempt in range(3):
        try:
            if not file.exists():
                response = requests.get(source, timeout=(15, 50))
                response.raise_for_status()
                with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
                    if archive.testzip() is not None:
                        raise ValueError(f"{name}: CRC error")
                tmp = file.with_suffix(".part")
                tmp.write_bytes(response.content)
                tmp.replace(file)
            data = file.read_bytes()
            return kind, year, source, name, len(data), sha256(data).hexdigest()
        except (requests.RequestException, ValueError, zipfile.BadZipFile) as err:
            if attempt == 2:
                return kind, year, source, name, 0, repr(err)


def main():
    (ROOT / "fonti-locali").mkdir(exist_ok=True)
    response = requests.get(CATALOG, timeout=30)
    response.raise_for_status()
    index = re.search(r"var dataSet = (.*?);", response.text)[1]
    entries = json.loads(re.sub(r",\s*\]", "]", index))
    wanted = [r for r in entries if r[0] == "camera" and int(r[1]) <= 2001
              or r[0] == "referendum" and r[1] in ("1978", "1985")]
    with ThreadPoolExecutor(max_workers=5) as pool:
        rows = list(pool.map(acquire, wanted))
    with (ROOT / "fonti-elezioni.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(("tipo", "anno", "allegato", "file", "byte", "sha256_o_errore"))
        writer.writerows(rows)
    print(f"{sum(bool(r[4]) for r in rows)}/{len(rows)}")


if __name__ == "__main__":
    main()
