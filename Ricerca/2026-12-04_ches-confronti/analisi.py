"""Compare CHES with recorded votes, referenda, and earlier survey benchmarks."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CHES = REPO / "Ricerca/2026-12-04_ches"
ATLAS = REPO / "Basi di lavoro/Mosaico10PV"
BASE = "Dieci province"
AXES = ["lrgen", "lrecon", "galtan", "eu_position"]

territories = pd.read_csv(CHES / "profili-ches-territori.csv")
axes_and_direct = [*AXES, "lrgen_solo_dirette"]
for axis in axes_and_direct:
    reference = territories[territories.territorio.eq(BASE)].set_index("elezione")[axis]
    territories[f"scarto_{axis}"] = territories[axis] - territories.elezione.map(reference)

atlas = json.loads((REPO / "src/dati.json").read_text(encoding="utf-8"))
town_codes = [row[0] for row in atlas["towns"]]
scores = [
    {"elezione": key, "Codice Istat": town_codes[int(i)], "saldo_atlante": value,
     "scarto_saldo_atlante": value - atlas["orientation"][key]["province"]}
    for key in territories.elezione.unique()
    for i, value in atlas["orientation"][key]["towns"].items()
]
local = pd.read_csv(CHES / "profili-ches-comuni.csv", dtype={"Codice Istat": str})
local = local.merge(pd.DataFrame(scores), on=["elezione", "Codice Istat"], validate="one_to_one")
vote_panel = pd.read_csv(ATLAS / "voto-comunale-1946-2024.csv", sep=";", dtype={"Codice Istat": str})
local = local.merge(vote_panel[["elezione", "Codice Istat", "validi"]], on=["elezione", "Codice Istat"], validate="one_to_one")
groups = pd.read_csv(REPO / "Ricerca/2026-12-03_cluster/comuni.csv", dtype={"istat": str})
regions = {BASE: groups.istat}
for name in ("Meratese", "Brianza centrale allargata", "Vimercatese"):
    regions[name] = groups.loc[groups[name], "istat"]
for name in ("Merate", "Olgiate Molgora", "Vimercate", "Milano"):
    regions[name] = groups.loc[groups.Comune.eq(name), "istat"]

# Recover exact signed balances from the list-level inputs for each named territory.
votes = pd.read_csv(ATLAS / "voti-di-lista-1946-2024.csv", sep=";", dtype={"Codice Istat": str})
dates = set(territories.elezione)
votes = votes[votes.elezione.isin(dates)].copy()
taxonomy = pd.read_csv(ATLAS / "classificazione-saldo-storico-rivista.csv", sep=";")
taxonomy.columns = ["elezione", "lista", "segno"]
votes = votes.merge(taxonomy, on=["elezione", "lista"], validate="many_to_one", how="left")
assert votes.segno.notna().all()
votes["firmati"] = votes.voti * votes.segno
territory_balances = []
for place, ids in regions.items():
    records = votes[votes["Codice Istat"].isin(ids)].groupby("elezione")[["voti", "firmati"]].sum()
    records["saldo_atlante"] = 100 * records.firmati / records.voti
    territory_balances.append(records[["saldo_atlante"]].assign(territorio=place))
territories = territories.merge(pd.concat(territory_balances).reset_index(), on=["elezione", "territorio"], validate="one_to_one")
reference = territories[territories.territorio.eq(BASE)].set_index("elezione").saldo_atlante
territories["scarto_saldo_atlante"] = territories.saldo_atlante - territories.elezione.map(reference)
assert np.allclose(reference, reference.index.map(lambda name: atlas["orientation"][name]["province"]))
territories.to_csv(HERE / "confronto-territori.csv", index=False, float_format="%.8f")

def correlation(left, right, geo):
    ranks = pd.concat([left, right, geo], axis=1).dropna()
    pair = ranks.iloc[:, :2].rank()
    within = pair - pair.groupby(ranks.iloc[:, 2]).transform("mean")
    return len(pair), pair.iloc[:, 0].corr(pair.iloc[:, 1]), within.iloc[:, 0].corr(within.iloc[:, 1])

rows = []
for election, frame in local.groupby("elezione"):
    for axis in axes_and_direct:
        n, rho, within = correlation(frame[axis], frame.saldo_atlante, frame.Provincia)
        rows.append((election, "saldo_atlante", axis, n, rho, within))

refs = pd.read_csv(ATLAS / "referendum-2016-2025-2026.csv", sep=";", dtype={"Codice Istat": str})
by_year = refs.set_index(["anno", "Codice Istat"])
by_year["affluenza_25"] = 100 * by_year.votanti / by_year.elettori
by_year["no_26"] = 100 * by_year.no / (by_year.si + by_year.no)
latest = local[local.elezione.eq("europee_2024")].set_index("Codice Istat")
latest = latest.join(by_year.loc[2025, ["affluenza_25"]]).join(by_year.loc[2026, ["no_26"]])
for ref in ("affluenza_25", "no_26"):
    for axis in [*axes_and_direct, "saldo_atlante"]:
        n, rho, within = correlation(latest[axis], latest[ref], latest.Provincia)
        rows.append(("europee_2024", ref, axis, n, rho, within))
pd.DataFrame(rows, columns=["elezione", "riscontro", "misura", "comuni", "rho_spearman",
                            "correlazione_ranghi_entro_provincia"]).to_csv(
    HERE / "confronto-correlazioni-comuni.csv", index=False, float_format="%.8f"
)

# Symmetric two-period decomposition on exactly the same party families, renormalized.
OLD, NEW = "europee_2019", "europee_2024"
party_map = {
    OLD: {"LEGA SALVINI PREMIER": "Lega", "FRATELLI D’ITALIA": "FdI", "PARTITO DEMOCRATICO": "PD",
          "FORZA ITALIA": "FI", "MOVIMENTO 5 STELLE": "M5S"},
    NEW: {"LEGA SALVINI PREMIER": "Lega", "FRATELLI D’ITALIA": "FdI", "PARTITO DEMOCRATICO": "PD",
          "FORZA ITALIA - NOI MODERATI - PPE": "FI", "MOVIMENTO 5 STELLE": "M5S"},
}
links = pd.read_csv(CHES / "raccordo-liste-ches.csv")
map_rows = pd.DataFrame([(year, label.replace("’", "'"), name) for year, mapping in party_map.items()
                         for label, name in mapping.items()], columns=["elezione", "chiave", "partito"])
links["chiave"] = links.lista.str.replace("’", "'", regex=False)
positions = links.merge(map_rows, on=["elezione", "chiave"], validate="one_to_one")
assert len(positions) == 10 and positions[AXES].notna().all().all()
positions = positions[["elezione", "lista", "partito", *AXES]]
components, counterfactual = [], []
for name, ids in regions.items():
    counts = votes[votes["Codice Istat"].isin(ids) & votes.elezione.isin((OLD, NEW))].groupby(
        ["elezione", "lista"], as_index=False).voti.sum()
    totals = counts.groupby("elezione").voti.sum()
    basket = positions.merge(counts, on=["elezione", "lista"], how="left", validate="one_to_one")
    basket["quota_copertura"] = basket.voti / basket.elezione.map(totals)
    basket["peso"] = basket.voti / basket.groupby("elezione").voti.transform("sum")
    before = basket[basket.elezione.eq(OLD)].set_index("partito")
    after = basket[basket.elezione.eq(NEW)].set_index("partito")
    midpoint = (after[AXES] + before[AXES]) / 2
    vote_mix = midpoint.mul(after.peso - before.peso, axis=0)
    party_shift = (after[AXES] - before[AXES]).mul((after.peso + before.peso) / 2, axis=0)
    old_scores = before[AXES].mul(before.peso, axis=0).sum()
    new_scores = after[AXES].mul(after.peso, axis=0).sum()
    assert np.allclose(new_scores - old_scores, vote_mix.sum() + party_shift.sum())
    for axis in AXES:
        counterfactual.append(dict(territorio=name, asse=axis, punteggio_2019=old_scores[axis],
                                   punteggio_2024=new_scores[axis], variazione=new_scores[axis]-old_scores[axis],
                                   contributo_quote=vote_mix[axis].sum(), contributo_posizioni=party_shift[axis].sum(),
                                   copertura_2019=before.quota_copertura.sum()*100,
                                   copertura_2024=after.quota_copertura.sum()*100))
        for party in midpoint.index:
            components.append(dict(territorio=name, asse=axis, partito=party,
                                   quota_validi_2019=before.at[party, "quota_copertura"]*100,
                                   quota_validi_2024=after.at[party, "quota_copertura"]*100,
                                   contributo_quote=vote_mix.at[party, axis],
                                   contributo_posizioni=party_shift.at[party, axis]))
pd.DataFrame(counterfactual).to_csv(HERE / "ches-2019-2024-scomposizione.csv", index=False, float_format="%.8f")
pd.DataFrame(components).to_csv(HERE / "ches-2019-2024-partiti.csv", index=False, float_format="%.8f")
