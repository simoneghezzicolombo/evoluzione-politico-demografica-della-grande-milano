"""Join aggregate EES placements to the two 1994 municipal list ballots."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ATLAS = REPO / "Basi di lavoro/Mosaico10PV"
ELECTIONS = ["camera_1994", "europee_1994"]
BASE = "Dieci province"
CORE = "Brianza centrale allargata"
MERATESE = "Meratese"
PARTIES = ["Forza Italia", "PDS", "PPI", "Alleanza Nazionale", "Rifondazione", "Lega Nord", "Verdi"]
AXES = {
    # First variable and direction of the original 1–10 scale.
    "sinistra": (118, -1),
    "ECU": (42, 1),
    "programma occupazione": (54, -1),
    "apertura frontiere": (66, -1),
}
LISTS = dict(zip([
    "FORZA ITALIA", "PDS", "P.POPOLARE ITALIANO", "ALLEANZA NAZIONALE",
    "RIFONDAZIONE COMUNISTA", "LEGA NORD", "FED.DEI VERDI",
], PARTIES, strict=True))
LISTS["FEDERAZIONE DEI VERDI"] = "Verdi"
EXPECTED_SHA256 = "86a304267ee6f39864680cedfa1a4fdbea67c9e99eff39e0466acbf283ab5a85"


def survey_scores(source):
    digest = sha256(source.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(f"File ZA2865 diverso dalla versione verificata ({digest})")
    columns = {axis: [f"v{i}_ita" for i in range(first, first + len(PARTIES))]
               for axis, (first, _) in AXES.items()}
    fields = ["country", "survey", "migrants", "v2_ita", "v3"] + sum(columns.values(), [])
    respondents = pd.read_stata(source, columns=fields, convert_categoricals=False)
    italy = respondents.query("country == 5 and survey == 411 and migrants == 0").copy()
    assert len(italy) == 1065 and italy.v3.gt(0).all()
    outside = italy[~italy.v2_ita.isin([3, 4])]
    rows = []
    for axis, variables in columns.items():
        response = italy[variables]
        complete = italy[response.ge(1).all(axis=1) & response.le(10).all(axis=1)]
        variants = [("Italia ponderata", italy, True), ("Italia non ponderata", italy, False),
                    ("Italia risposte complete", complete, True), ("Italia senza Lombardia e Milano", outside, True)]
        for variant, sample, weighted in variants:
            for variable, party in zip(variables, PARTIES, strict=True):
                valid = sample.loc[sample[variable].between(1, 10)]
                weights = valid.v3 if weighted else np.ones(len(valid))
                raw = np.average(valid[variable], weights=weights)
                direction = AXES[axis][1]
                rows.append({"asse": axis, "partito": party, "variante": variant, "variabile": variable,
                             "n_campione": len(sample), "n_risposte": len(valid), "posizione_originale": raw,
                             "posizione": raw if direction == 1 else 11 - raw})
    return pd.DataFrame(rows)


def municipal_counts():
    metadata = pd.read_csv(REPO / "Ricerca/2026-12-03_cluster/comuni.csv", dtype={"istat": str}).set_index("istat")
    votes = pd.read_csv(ATLAS / "voti-di-lista-1946-2024.csv", sep=";", dtype={"Codice Istat": str})
    votes = votes[votes.elezione.isin(ELECTIONS)].rename(columns={"Codice Istat": "istat"})
    classified = pd.read_csv(ATLAS / "classificazione-saldo-storico-rivista.csv", sep=";")
    classified.columns = ["elezione", "lista", "segno"]
    votes = votes.merge(classified, on=["elezione", "lista"], how="left", validate="many_to_one")
    assert votes.segno.notna().all() and votes.voti.ge(0).all()
    votes["valido"] = votes.voti * votes.segno
    votes["partito"] = votes.lista.map(LISTS)
    assert set(votes.groupby("elezione").partito.nunique()) == {7}
    votes["saldo_EES"] = votes.valido.where(votes.partito.notna(), 0)
    index = ["elezione", "istat"]
    counts = votes.groupby(index).agg(validi=("voti", "sum"), saldo_atlante=("valido", "sum"),
                                     saldo_EES=("saldo_EES", "sum"))
    parts = votes.pivot_table(index=index, columns="partito", values="voti", aggfunc="sum", fill_value=0)
    counts = counts.join(parts).fillna(0)
    counts["validi_EES"] = counts[PARTIES].sum(axis=1)
    assert counts.validi.ge(counts.validi_EES).all()
    eligible = counts.query("validi > 0 and validi_EES > 0").reset_index()
    matched = eligible.groupby("istat").elezione.nunique().loc[lambda s: s.eq(2)].index
    assert matched.isin(metadata.index).all()
    return eligible[eligible.istat.isin(matched)].set_index(index), metadata.loc[matched]


def aggregate(counts, metadata):
    capitals = {"Novara", "Varese", "Como", "Milano", "Bergamo", "Pavia", "Cremona", "Lecco", "Lodi", "Monza"}
    areas = {
        BASE: metadata.index,
        "Dieci province senza Milano": metadata.index[metadata.Comune.ne("Milano")],
        "Dieci province senza capoluoghi": metadata.index[~metadata.Comune.isin(capitals)],
        "Dieci province senza Meratese": metadata.index[~metadata[MERATESE]],
    }
    for area in [MERATESE, CORE, "Brianza centrale (9)", "Vimercatese"]:
        exclusive = ~metadata[MERATESE] if area.startswith("Brianza centrale") else True
        areas[area] = metadata.index[metadata[area] & exclusive]
    for town in ["Milano", "Monza", "Vimercate", "Merate", "Olgiate Molgora", "Seregno", "Busto Arsizio"]:
        areas[town] = metadata.index[metadata.Comune.eq(town)]
    for province in sorted(metadata.Provincia.unique()):
        areas[province + " · provincia"] = metadata.index[metadata.Provincia.eq(province)]
    aggregate_rows = []
    for name, members in areas.items():
        subset = counts.loc[counts.index.get_level_values("istat").isin(members)]
        aggregate_rows.append(subset.groupby("elezione").sum().assign(territorio=name, comuni=len(members)))
    return pd.concat(aggregate_rows).reset_index().set_index(["elezione", "territorio"])


def positions(counts, scores):
    positions = counts[PARTIES].dot(scores.reindex(PARTIES)).div(counts.validi_EES)
    return positions


def score_territories(totals, scores):
    rows = []
    references = [BASE, "Dieci province senza Milano", "Dieci province senza capoluoghi",
                  "Dieci province senza Meratese", CORE, "Brianza centrale (9)"]
    for (axis, variant), group in scores.groupby(["asse", "variante"], sort=False):
        means = positions(totals, group.set_index("partito").posizione)
        for reference in references:
            ref_by_election = means.xs(reference, level="territorio")
            ref = means.index.get_level_values("elezione").map(ref_by_election)
            rows.append(totals[["comuni", "validi", "validi_EES"]].assign(
                asse=axis, variante=variant, riferimento=reference, posizione=means,
                posizione_riferimento=ref, scarto=means - ref,
            ))
    return pd.concat(rows).reset_index()


def party_contributions(totals, scores):
    main = scores.query("variante == 'Italia ponderata' and asse == 'sinistra'").set_index("partito").posizione
    shares = totals[PARTIES].div(totals.validi_EES, axis=0)
    valid_shares = totals[PARTIES].div(totals.validi, axis=0) * 100
    rows = []
    comparisons = [(MERATESE, CORE), (MERATESE, BASE), ("Vimercate", MERATESE),
                   ("Merate", BASE), ("Olgiate Molgora", BASE), ("Vimercate", BASE)]
    for place, reference in comparisons:
        difference = shares.xs(place, level="territorio") - shares.xs(reference, level="territorio")
        component = difference * (main - 5.5)
        actual = positions(totals, main)
        assert np.allclose(component.sum(axis=1), actual.xs(place, level="territorio") - actual.xs(reference, level="territorio"))
        for election in ELECTIONS:
            for party in PARTIES:
                rows.append({"elezione": election, "territorio": place, "riferimento": reference, "partito": party,
                             "quota_territorio_pp": valid_shares.loc[(election, place), party],
                             "quota_riferimento_pp": valid_shares.loc[(election, reference), party],
                             "scarto_quote_coperte_pp": 100 * difference.loc[election, party],
                             "contributo_scarto": component.loc[election, party]})
    return pd.DataFrame(rows)


def municipal_output(counts, metadata, scores, totals):
    communes = counts[["validi", "validi_EES"]].copy()
    communes["saldo_atlante_pp"] = 100 * counts.saldo_atlante / counts.validi
    for axis, group in scores.query("variante == 'Italia ponderata'").groupby("asse", sort=False):
        ratings = group.set_index("partito").posizione
        places = positions(counts, ratings)
        ref = positions(totals, ratings).xs(BASE, level="territorio")
        communes[f"scarto_{axis}"] = places - places.index.get_level_values("elezione").map(ref)
    communes = communes.reset_index().join(metadata[["Comune", "Provincia"]], on="istat")
    assert communes.duplicated(["elezione", "istat"]).sum() == 0
    return communes


def rank_checks(communes):
    rows = []
    enough = communes.validi_EES.ge(.90 * communes.validi).groupby(communes.istat).all()
    for sample, table in [("Tutti", communes), ("Entrambe copertura almeno 90%", communes[communes.istat.isin(enough[enough].index)])]:
        pivot = table.pivot(index="istat", columns="elezione", values=["saldo_atlante_pp", "scarto_sinistra"])
        for initial, final in [(("saldo_atlante_pp", e), ("scarto_sinistra", e)) for e in ELECTIONS] + [
            ((metric, ELECTIONS[0]), (metric, ELECTIONS[1])) for metric in ["saldo_atlante_pp", "scarto_sinistra"]
        ]:
            pair = pivot.loc[:, [initial, final]].dropna()
            rho = pair.rank().corr().iloc[0, 1]
            rows.append(dict(campione=sample, primo_indicatore=initial[0], prima_elezione=initial[1],
                             secondo_indicatore=final[0], seconda_elezione=final[1], n_comuni=len(pair), rho=rho))
    return pd.DataFrame(rows)


def uncovered_votes(totals, scores, territories):
    main = scores.query("variante == 'Italia ponderata' and asse == 'sinistra'").set_index("partito").posizione
    result = territories.query("variante == 'Italia ponderata' and asse == 'sinistra'").copy()
    result = result.set_index(["elezione", "territorio"])
    covered_total = totals[PARTIES].dot(main.reindex(PARTIES))
    uncovered = totals.validi - totals.validi_EES
    midpoint = (covered_total + 5.5 * uncovered) / totals.validi
    covered_balance = 100 * totals.saldo_EES / totals.validi_EES
    reference = pd.MultiIndex.from_arrays([result.index.get_level_values("elezione"), result.riferimento])
    result["scarto_segnato_sulle_sette_liste_pp"] = covered_balance.reindex(result.index) - covered_balance.reindex(reference).to_numpy()
    result["scarto_altre_liste_al_centro"] = midpoint.reindex(result.index) - midpoint.reindex(reference).to_numpy()
    # Fix missing party scores at the midpoint in the reference only, then solve for a tie.
    result["posizione_neutralizzante_altre_liste_locali"] = (
        midpoint.reindex(reference).to_numpy() * totals.validi.reindex(result.index)
        - covered_total.reindex(result.index)
    ) / uncovered.reindex(result.index).replace(0, np.nan)
    return result.reset_index().drop(columns=["asse", "variante"])


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("ees", type=Path, help="File Stata ZA2865.dta acquisito da GESIS")
    args = parser.parse_args()
    scores = survey_scores(args.ees)
    counts, metadata = municipal_counts()
    totals = aggregate(counts, metadata)
    territories = score_territories(totals, scores)
    territories["copertura_pct"] = 100 * territories.validi_EES / territories.validi
    atlas = (100 * totals.saldo_atlante / totals.validi).rename("saldo_atlante_pp")
    territories = territories.join(atlas, on=["elezione", "territorio"])
    territories["scarto_atlante_pp"] = territories.saldo_atlante_pp - atlas.reindex(
        pd.MultiIndex.from_frame(territories[["elezione", "riferimento"]])
    ).to_numpy()
    communes = municipal_output(counts, metadata, scores, totals)
    for filename, frame in {
        "posizioni-ees-aggregate.csv": scores,
        "confronti-territoriali.csv": territories,
        "contributi-partiti.csv": party_contributions(totals, scores),
        "posizioni-comunali.csv": communes,
        "concordanza-comunale.csv": rank_checks(communes),
        "sensibilita-liste-scoperte.csv": uncovered_votes(totals, scores, territories),
    }.items():
        frame.to_csv(HERE / filename, index=False, float_format="%.8f")


if __name__ == "__main__":
    main()
