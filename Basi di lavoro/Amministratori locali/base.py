from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import re
import unicodedata

import pandas as pd

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "Mosaico10PV"
OUT = ROOT / "elaborati"
OUT.mkdir(exist_ok=True)
YEARS = range(1986, 2011)
REFORM = pd.Timestamp("1993-03-28")

PROVINCES = {
    "BG": "BERGAMO", "CO": "COMO", "CR": "CREMONA", "LC": "LECCO",
    "LO": "LODI", "MB": "MONZA E DELLA BRIANZA", "MI": "MILANO",
    "NO": "NOVARA", "PV": "PAVIA", "VA": "VARESE",
}
LINEAGE = {
    "BG": {"BG", "LC"}, "CO": {"CO", "LC"}, "MI": {"MI", "LO", "MB", "LC"},
    "VA": {"VA"}, "PV": {"PV"}, "NO": {"NO"}, "CR": {"CR"},
    "LC": {"LC"}, "LO": {"LO"}, "MB": {"MB"},
}
PROV_CODES = {"003": "NO", "012": "VA", "013": "CO", "015": "MI",
              "016": "BG", "018": "PV", "019": "CR", "097": "LC",
              "098": "LO", "108": "MB"}


@lru_cache(maxsize=250_000)
def norm(value):
    decomposed = unicodedata.normalize("NFKD", str(value).upper())
    return " ".join(re.sub(r"[^\w]+", " ", "".join(c for c in decomposed
                                                if not unicodedata.combining(c))).split())


def town_key(value):
    return norm(value).replace(" ", "")


@lru_cache(maxsize=None)
def birth_town(value):
    return town_key(re.sub(r"\s*\([A-Z]{2,3}\)\s*$", "", value.strip(), flags=re.IGNORECASE))


def read_csv(path, **kwargs):
    for encoding in ("utf-8-sig", "cp1252", "latin1"):
        try:
            if hasattr(path, "seek"):
                path.seek(0)
            return pd.read_csv(path, encoding=encoding, dtype=str, keep_default_na=False, **kwargs)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"No supported encoding in {path}")


TOWNS = read_csv(BASE / "comuni-2026.csv", sep=";").rename(
    columns={"Codice Istat": "istat2026", "Comune": "comune2026", "Provincia": "provincia2026"})
TOWNS["nome_norm"] = TOWNS.comune2026.map(town_key)
GEO = TOWNS.set_index("istat2026").to_dict("index")
BY_NAME = {name: list(group.istat2026) for name, group in TOWNS.groupby("nome_norm")}
PROV_BY_NAME = {norm(name): code for code, name in PROVINCES.items()}
PROV_BY_NAME.update({"MONZA E BRIANZA": "MB", "MONZA BRIANZA": "MB", "MONZA": "MB"})
ALIASES = {}
for row in read_csv(ROOT / "raccordi-storici.csv").itertuples(index=False):
    candidates = BY_NAME.get(town_key(row.destinazione), [])
    if len(candidates) != 1:
        raise ValueError(f"Unknown or ambiguous current name: {row.destinazione}")
    ALIASES[row.provincia_storica, town_key(row.origine)] = candidates[0]


@lru_cache(maxsize=None)
def locate(province, name, old_code=""):
    key = town_key(name)
    if province not in LINEAGE:
        return None, "fuori_perimetro"
    alias = ALIASES.get((province, key))
    if alias:
        return alias, "variazione_documentata_o_provvisoria"
    if old_code in GEO and GEO[old_code]["nome_norm"] == key:
        return old_code, "codice_e_nome"
    candidates = [i for i in BY_NAME.get(key, []) if PROV_CODES[i[:3]] in LINEAGE[province]]
    if len(candidates) == 1:
        return candidates[0], "nome_e_provincia_compatibile"
    return None, "non_raccordato"


def geographic(frame, name="DESCRIZIONE_COMUNE", province="SIGLA_PROVINCIA", code="ISTAT_CODICE_COMUNE"):
    provinces = frame[province].map(lambda v: PROV_BY_NAME.get(norm(v), norm(v)))
    old_code = frame[code] if code in frame else [""] * len(frame)
    matches = [locate(p, n, c) for p, n, c in zip(provinces, frame[name], old_code)]
    matched = pd.DataFrame(matches, columns=["istat2026", "raccordo"], index=frame.index)
    return matched


def date_field(s):
    return pd.to_datetime(s, format="%d/%m/%Y", errors="coerce")


def load_admin(year):
    filename = next((ROOT / "originali/amministratori").glob(f"*3112{year}*.csv"))
    frame = read_csv(filename, sep=";")
    frame.insert(0, "riga_fonte", range(2, len(frame) + 2))
    frame["anno"] = year
    birth = date_field(frame.DATA_NASCITA).dt.strftime("%Y-%m-%d")
    birth = birth.where(birth.str.slice(0, 4).between("1870", str(year - 18)))
    key = frame.COGNOME.map(norm) + "|" + frame.NOME.map(norm) + "|" + birth
    frame["chiave"] = key.where(frame.COGNOME.str.strip().ne("") & frame.NOME.str.strip().ne(""))
    return frame


def label_role(value):
    value = norm(value)
    if value == "SINDACO":
        return "sindaco"
    if value.startswith(("ASSESSORE", "VICESINDACO")):
        return "assessore"
    if value.startswith(("CONSIGLIERE", "PRESIDENTE DEL CONSIGLIO", "VICEPRESIDENTE DEL CONSIGLIO")):
        return "consigliere"
    return "altro"


def resolve_party(value):
    raw = value.upper().strip()
    if not raw:
        return "mancante"
    if "|" in raw:
        parts = {resolve_party(part) for part in raw.split("|")}
        if parts <= {"PCI", "PDS"}:
            return "PCI/PDS"
        return "etichetta multipla"
    label = norm(raw)
    if "CEN SIN" in label or label.startswith(("CENTRO SINISTRA", "ULIVO", "L ULIVO", "L UNIONE", "PROGRESSISTI")):
        return "centrosinistra esplicito"
    if "CEN DES" in label or label.startswith(("CENTRO DESTRA", "POLO PER", "CASA DELLE LIBERTA")):
        return "centrodestra esplicito"
    if label.startswith("LISTA CIVICA") or label.startswith("LISTE CIVICHE"):
        return "civica senza orientamento"
    if label in ("CENTRO", "IND", "INDIPENDENTE", "SINISTRA", "DESTRA", "POPOLARI"):
        return {"IND": "indipendente", "INDIPENDENTE": "indipendente"}.get(label, label.lower() + " generico")
    if label in ("DC", "DEMOCRAZIA CRISTIANA"):
        return "DC"
    if label in ("PCI", "PARTITO COMUNISTA ITALIANO"):
        return "PCI"
    if label in ("PDS", "PARTITO DEMOCRATICO DELLA SINISTRA"):
        return "PDS"
    if label.startswith("DEMOCRATICI SINISTRA") or label == "DS":
        return "DS"
    if label in ("PARTITO DEMOCRATICO", "PD"):
        return "PD"
    if label in ("PSI", "PARTITO SOCIALISTA ITALIANO"):
        return "PSI"
    if label in ("PSDI", "PRI", "PLI"):
        return label
    if label.startswith(("MSI", "MOVIMENTO SOCIALE ITALIANO")):
        return "MSI"
    if label in ("ALLEANZA NAZIONALE", "AN"):
        return "AN"
    if label in ("FORZA ITALIA", "FI"):
        return "FI"
    if label in ("IL POPOLO DELLA LIBERTA", "PDL"):
        return "PdL"
    if label.startswith(("LEGA NORD", "LEGA LOMB", "LEGA PENSIONATI")) and label != "LEGA PENSIONATI":
        return "Lega e alleati" if any(k in label for k in ("ALTRE", "ALTRI", "CIVICH", "PDL")) else "Lega"
    if label in ("PPI", "PPI POP", "P POPOLARE ITALIANO", "PARTITO POPOLARE ITALIANO", "TENDENTI PARTITO POPOLARE ITALIANO"):
        return "PPI"
    if label in ("CCD", "CENTRO CRISTIANO DEMOCRATICO", "CDU", "UDC", "DEMOCRAZIA EUROPEA"):
        return label
    if label.startswith("RIFONDAZIONE COMUNISTA") or label in ("RC", "PRC"):
        return "PRC"
    if label.startswith(("PARTITO DEI COMUNISTI ITALIANI", "COMUNISTI ITALIANI")) or label == "PDCI":
        return "PdCI"
    if label in ("VERDI", "FED LISTE VERDI", "FEDERAZIONE DEI VERDI", "LISTA VERDE"):
        return "Verdi"
    if label in ("DEM PROL", "DEMOCRAZIA PROLETARIA", "DP"):
        return "DP"
    if label in ("P RAD", "PARTITO RADICALE"):
        return "Radicali"
    if label in ("LA MARGHERITA", "MARGHERITA", "DEM LA MARGHERITA"):
        return "Margherita"
    return "altra etichetta non classificata"


def person_id(key):
    return sha256(key.encode("utf-8")).hexdigest()[:24]


def load_panel():
    keys = set()
    for year in YEARS:
        frame = load_admin(year)
        local = frame[frame.SIGLA_PROVINCIA.isin(PROVINCES)]
        local = local.join(geographic(local))
        keys.update(local.loc[local.istat2026.notna(), "chiave"].dropna())
    pieces, checks, crosswalk = [], [], []
    for year in YEARS:
        frame = load_admin(year)
        local = frame[frame.SIGLA_PROVINCIA.isin(PROVINCES)].copy()
        local = local.join(geographic(local))
        crosswalk.append(local[["anno", "SIGLA_PROVINCIA", "ISTAT_CODICE_COMUNE",
                               "DESCRIZIONE_COMUNE", "istat2026", "raccordo"]].drop_duplicates())
        linked = frame[frame.chiave.isin(keys)].drop(columns=["anno"])
        indexed = local[local.istat2026.notna()].index
        linked = linked.loc[~linked.index.isin(indexed)]
        linked = linked.join(geographic(linked))
        combined = pd.concat([local.loc[indexed], linked], ignore_index=True)
        combined["anno"] = year
        combined["ambito"] = combined.istat2026.notna()
        combined["data_elezione"] = date_field(combined.DATA_ELEZIONE)
        combined["data_nomina"] = date_field(combined.DATA_NOMINA)
        combined["data_nascita"] = date_field(combined.DATA_NASCITA).where(combined.chiave.notna())
        combined["ruolo"] = combined.DESCRIZIONE_CARICA.map(label_role)
        combined["partito"] = combined.PARTITO_LISTA_COALIZIONE.map(resolve_party)
        combined["eta"] = year - combined.data_nascita.dt.year
        combined["sede_storica"] = combined.CODICE_REGIONE + "/" + combined.DESCRIZIONE_COMUNE.map(town_key)
        combined["luogo"] = combined.istat2026.fillna(combined.sede_storica)
        combined["pop_legale"] = pd.to_numeric(combined.POPOLAZIONE_CENSITA, errors="coerce")
        combined["donna"] = combined.SESSO.str.upper().map({"F": 1.0, "M": 0.0})
        grade = combined.TITOLO_DI_STUDIO.str.strip()
        combined["laurea"] = grade.str.contains(r"LAUREA|DOTTORATO", regex=True).astype(float).where(grade.ne(""))
        combined["nato_in_comune"] = (combined.SEDE_NASCITA.map(birth_town) ==
                                      combined.DESCRIZIONE_COMUNE.map(town_key)).astype(float).where(
                                          combined.SEDE_NASCITA.str.strip().ne(""))
        pieces.append(combined)
        checks.append({"anno": year, "righe_italia": len(frame), "comuni_area": local.istat2026.nunique(),
                       "righe_area": len(indexed), "righe_area_linkabili": local.loc[indexed].chiave.notna().sum(),
                       "righe_fuori_area_collegate": linked.istat2026.isna().sum()})
        print("Anagrafe", year, len(indexed), flush=True)
    data = pd.concat(pieces, ignore_index=True)
    candidates = data[data.chiave.notna()].assign(
        luogo_nascita_norm=lambda f: f.SEDE_NASCITA.map(birth_town).replace("", pd.NA),
        sesso_norm=lambda f: f.SESSO.str.strip().str.upper().replace("", pd.NA))
    conflicts = candidates.groupby("chiave")[["luogo_nascita_norm", "sesso_norm"]].nunique()
    # Disagreement in birthplace can be a correction or a homonym. Leave those histories apart.
    ambiguous = conflicts.index[conflicts.max(axis=1).gt(1)]
    data["link"] = "esatto"
    data.loc[data.chiave.isna(), "link"] = "dati insufficienti"
    data.loc[data.chiave.isin(ambiguous), "link"] = "conflitto da verificare"
    safe = data.loc[data.link.eq("esatto"), "chiave"]
    data["id_persona"] = safe.map({k: person_id(k) for k in safe.unique()})
    turnover = data[data.ambito].groupby("anno").link.value_counts().unstack(fill_value=0)
    pd.DataFrame(checks).merge(turnover, on="anno").to_csv(OUT / "qualita-annuale.csv", index=False)
    pd.concat(crosswalk).to_csv(OUT / "raccordo-territoriale.csv", index=False)
    return data.drop(columns="chiave")
