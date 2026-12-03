from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from urllib.parse import urljoin
import csv
import time

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "originali" / "amministratori"
HOST = "https://dait.interno.gov.it"
YEAR_PAGE = HOST + "/elezioni/open-data/dati-amministratori-locali-in-carica-al-31-dicembre-{}"


def download_year(year):
    page = YEAR_PAGE.format(year)
    for attempt in range(3):
        try:
            response = requests.get(page, timeout=30)
            response.raise_for_status()
            anchors = BeautifulSoup(response.content, "html.parser").select("a[href]")
            url, = [urljoin(page, a["href"]) for a in anchors
                    if f"amministratori_comuni3112{year}" in a["href"].lower()]
            path = RAW / Path(url).name
            if not path.exists():
                tmp = path.with_suffix(path.suffix + ".part")
                with requests.get(url, timeout=(15, 60), stream=True) as data:
                    data.raise_for_status()
                    with tmp.open("wb") as target:
                        for chunk in data.iter_content(2**19):
                            target.write(chunk)
                with tmp.open("rb") as file:
                    header = file.read(160)
                if b"COMUNE" not in header and not header.startswith(b"PK"):
                    raise ValueError(f"{year}: attachment is not a municipal file")
                tmp.replace(path)
            with path.open("rb") as file:
                checksum = sha256()
                for chunk in iter(lambda: file.read(2**20), b""):
                    checksum.update(chunk)
            return year, page, url, path.name, path.stat().st_size, checksum.hexdigest()
        except (requests.RequestException, ValueError) as err:
            if attempt == 2:
                return year, page, "", "", "", repr(err)
            time.sleep(attempt + 1)


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=5) as pool:
        rows = list(pool.map(download_year, range(1986, 2011)))
    with (ROOT / "fonti-amministratori.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(("anno", "pagina", "allegato", "file", "byte", "sha256_o_errore"))
        writer.writerows(rows)
    for year, _, url, file, size, status in rows:
        print(year, file, size if url else status)


if __name__ == "__main__":
    main()
