from collections import Counter
import io
import re
import zipfile

import pandas as pd

from base import ROOT, OUT, geographic, read_csv


def input_tables(kind):
    for path in sorted((ROOT / "originali" / kind).glob("*.zip")):
        date = pd.to_datetime(path.stem.split("-")[-1], format="%Y%m%d")
        with zipfile.ZipFile(path) as archive:
            for name in archive.namelist():
                payload = archive.read(name)
                if not payload.strip() or "legenda" in name.lower():
                    continue
                content = io.BytesIO(payload)
                ext = name.rsplit(".", 1)[-1].lower()
                if ext in ("csv", "txt"):
                    frame = read_csv(content, sep=";")
                elif ext == "xlsx":
                    frame = pd.read_excel(content, dtype=str, keep_default_na=False)
                else:
                    continue
                frame.columns = [re.sub(r"[^A-Z0-9]", "", str(c).upper()) for c in frame]
                if not {"PROVINCIA", "COMUNE"}.issubset(frame):
                    print("Schema da verificare", path.name, name, list(frame.columns))
                    continue
                frame["data"] = date
                frame["file_fonte"] = path.name + "/" + name
                frame = frame.join(geographic(frame, "COMUNE", "PROVINCIA", "ISTAT"))
                yield frame


def numbers(series):
    return pd.to_numeric(series.astype("string").str.strip().str.replace(",", ".", regex=False),
                         errors="coerce")


def select_records():
    municipal = pd.concat(input_tables("comunali"), ignore_index=True)
    ref = pd.concat(input_tables("referendum"), ignore_index=True)
    quality = municipal.groupby(["data", "file_fonte"], as_index=False).agg(
        righe=("COMUNE", "size"), comuni_mosaico=("istat2026", "nunique"))
    quality.to_csv(OUT / "qualita-eligendo.csv", index=False)
    local = municipal[municipal.istat2026.notna()].copy()
    local.to_parquet(OUT / "comunali-originali-raccordate.parquet", index=False)
    local["turno"] = numbers(local.TURNO).fillna(1).astype(int)
    local["eleggibili"] = numbers(local.ELETTORI.fillna(local.ELETTORITOTALI))
    local["votanti"] = numbers(local.VOTANTI.fillna(local.VOTANTITOTALI))
    local["voti_lista"] = numbers(local.VOTILISTA)
    local["seggi_lista"] = numbers(local.SEGGILISTA)
    local["voti_candidato"] = numbers(local.VOTICANDIDATO)
    history = ["istat2026", "PROVINCIA", "COMUNE", "data", "turno"]
    lists = local.loc[local.LISTA.fillna("").str.strip().ne(""),
                      history + ["file_fonte", "LISTA", "COGNOME", "NOME", "voti_lista", "seggi_lista"]]
    lists.drop_duplicates().to_csv(OUT / "liste-comunali.csv", index=False)
    records = local[local.COGNOME.fillna("").str.strip().ne("")]
    candidates = records[history + ["COGNOME", "NOME", "ELETTO", "voti_candidato"]].drop_duplicates()
    candidates.to_csv(OUT / "candidati-sindaco.csv", index=False)
    turnout = local.groupby(history, as_index=False).agg(
        elettori=("eleggibili", "max"), votanti=("votanti", "max"),
        conflitto_elettori=("eleggibili", lambda s: s.nunique() > 1),
        conflitto_votanti=("votanti", lambda s: s.nunique() > 1))
    candidates = candidates.assign(
        eletto=candidates.ELETTO.fillna("").str.upper().eq("S"),
        nome_eletto=(candidates.COGNOME + " " + candidates.NOME.fillna("")))
    counts = candidates.groupby(history, as_index=False).agg(
        candidati_sindaco=("COGNOME", "size"), marcature_eletto=("eletto", "sum"))
    elected = candidates[candidates.eletto].groupby(history).nome_eletto.agg(lambda s: " | ".join(sorted(set(s))))
    elections = turnout.merge(counts, on=history, how="left").merge(elected, on=history, how="left")
    elections.to_csv(OUT / "comune-elezione-eligendo.csv", index=False)
    ref = ref[ref.istat2026.notna()].copy()
    for col in ("ELETTORI", "VOTANTI", "NUMVOTISI", "NUMVOTINO", "SCHEDEBIANCHE"):
        ref[col] = numbers(ref[col])
    ref.to_csv(OUT / "referendum-storici.csv", index=False)
    print("Comunali", len(elections), elections.istat2026.nunique(),
          "candidature", len(candidates), "liste", len(lists),
          "referendum per anno e quesito", Counter(zip(ref.data.dt.year, ref.NUMREFERENDUM)))


if __name__ == "__main__":
    select_records()
