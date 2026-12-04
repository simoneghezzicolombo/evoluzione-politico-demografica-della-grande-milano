"""Report territorial gaps in original units and municipal standard deviations."""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ATLAS = REPO / "Basi di lavoro/Mosaico10PV"
BASE = "Dieci province"
groups = pd.read_csv(REPO / "Ricerca/2026-12-03_cluster/comuni.csv", dtype={"istat": str})
areas = {BASE: groups.istat}
for name in ("Meratese", "Brianza centrale allargata", "Vimercatese"):
    areas[name] = groups.loc[groups[name], "istat"]
for name in ("Merate", "Olgiate Molgora", "Vimercate", "Milano", "Monza", "Seregno", "Busto Arsizio"):
    areas[name] = groups.loc[groups.Comune.eq(name), "istat"]

output = []

def record(election, metric, municipality, values, direction, unit):
    observed = municipality.dropna()
    spread = observed.std(ddof=0)
    assert spread > 0
    for area, value in values.items():
        native_gap = value - values[BASE]
        output.append(dict(consultazione=election, indicatore=metric, territorio=area,
                           valore=value, riferimento_10p=values[BASE], scarto_nativo=native_gap,
                           unita_nativa=unit, deviazione_standard_comuni=spread,
                           scarto_standardizzato=direction * native_gap / spread,
                           comuni_riferimento=len(observed),
                           comuni_territorio=observed.index.isin(areas[area]).sum()))

def weighted_scores(counts, denominator, numerator):
    values = {}
    for area, members in areas.items():
        selected = counts.loc[counts.index.isin(members)]
        if len(selected):
            values[area] = selected[numerator].sum() / selected[denominator].sum()
    return values

votes = pd.read_csv(ATLAS / "voti-di-lista-1946-2024.csv", sep=";", dtype={"Codice Istat": str})
taxonomy = pd.read_csv(ATLAS / "classificazione-saldo-storico-rivista.csv", sep=";")
taxonomy.columns = ["elezione", "lista", "segno"]
votes = votes.merge(taxonomy, on=["elezione", "lista"], validate="many_to_one", how="left")
assert votes.segno.notna().all()
votes["punti"] = 100 * votes.voti * votes.segno
for election, frame in votes.groupby("elezione"):
    counts = frame.groupby("Codice Istat")[["voti", "punti"]].sum()
    record(election, "Saldo atlante", counts.punti / counts.voti,
           weighted_scores(counts, "voti", "punti"), 1, "pp")

ches_dir = REPO / "Ricerca/2026-12-04_ches"
ches_local = pd.read_csv(ches_dir / "profili-ches-comuni.csv", dtype={"Codice Istat": str})
ches_areas = pd.read_csv(ches_dir / "profili-ches-territori.csv")
for election, frame in ches_local.groupby("elezione"):
    local = frame.set_index("Codice Istat")
    values = ches_areas[ches_areas.elezione.eq(election)].set_index("territorio")
    for axis, metric, direction, unit in (
        ("lrgen", "CHES generale", -1, "0–10"),
        ("lrgen_solo_dirette", "CHES generale, soli raccordi diretti", -1, "0–10"),
        ("lrecon", "CHES economia", -1, "0–10"),
        ("galtan", "CHES valori", -1, "0–10"),
        ("eu_position", "CHES integrazione europea", 1, "1–7"),
    ):
        record(election, metric, local[axis], values[axis].to_dict(), direction, unit)

historic_dir = REPO / "Ricerca/2026-12-04_prima-repubblica"
historic = pd.read_csv(historic_dir / "raccordo-sondaggi-voti.csv")
covered = votes.merge(historic[["elezione", "lista", "posizione"]], on=["elezione", "lista"],
                      validate="many_to_one")
covered["punti_sondaggio"] = covered.voti * covered.posizione
for election, frame in covered.groupby("elezione"):
    counts = frame.groupby("Codice Istat")[["voti", "punti_sondaggio"]].sum()
    is_barnes = election == "camera_1968"
    record(election, "Barnes sinistra–destra" if is_barnes else "Ray integrazione europea",
           counts.punti_sondaggio / counts.voti, weighted_scores(counts, "voti", "punti_sondaggio"),
           -1 if is_barnes else 1, "0–99" if is_barnes else "1–7")

referenda = pd.read_csv(ATLAS / "referendum-2016-2025-2026.csv", sep=";", dtype={"Codice Istat": str})
for year, frame in referenda.groupby("anno"):
    counts = frame.set_index("Codice Istat").copy()
    if year == 2025:
        metric = "Affluenza cittadinanza"
        counts["base"], counts["risultato"] = counts.elettori, 100 * counts.votanti
    else:
        metric = "Sì alla riforma costituzionale" if year == 2016 else "No sulla giustizia"
        counts["base"] = counts.si + counts.no
        counts["risultato"] = 100 * (counts.si if year == 2016 else counts.no)
    counts = counts[counts.base.gt(0)]
    record(f"referendum_{year}", metric, counts.risultato / counts.base,
           weighted_scores(counts, "base", "risultato"), 1, "pp")

table = pd.DataFrame(output).sort_values(["consultazione", "indicatore", "territorio"])
assert not table.duplicated(["consultazione", "indicatore", "territorio"]).any()
assert np.isclose(table.loc[table.territorio.eq(BASE), "scarto_standardizzato"], 0).all()
table.to_csv(HERE / "scarti-dalle-dieci-province.csv", index=False, float_format="%.8f")
