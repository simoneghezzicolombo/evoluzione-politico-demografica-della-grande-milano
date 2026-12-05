"""Compare party-list votes and constituency votes on the 1994–2001 municipal panel."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ADMIN = REPO / "Basi di lavoro/Amministratori locali"
ATLAS = REPO / "Basi di lavoro/Mosaico10PV"
sys.path.insert(0, str(ADMIN))
from base import town_key  # noqa: E402

DATES = {1994: "19940327", 1996: "19960421", 2001: "20010513"}
CIRC = ("LOMBARDIA 1", "LOMBARDIA 2", "LOMBARDIA 3", "PIEMONTE 2")
SEAT = ["circ", "coll", "comune"]
LISTS = {
    1994: {"sinistra": ["PDS", "RIFONDAZIONE COMUNISTA", "FEDERAZIONE DEI VERDI", "PSI", "LA RETE-MOV.DEM.", "ALLEANZA DEMOCRATICA"],
           "polo": ["FORZA ITALIA", "LEGA NORD", "CENTRO CRIST.DEM."], "an_autonoma": ["ALLEANZA NAZIONALE"],
           "centro": ["P.POPOLARE ITALIANO", "PATTO SEGNI"], "popolari": ["P.POPOLARE ITALIANO"]},
    1996: {"sinistra": ["PDS", "RIFONDAZIONE COMUNISTA", "FEDERAZIONE DEI VERDI", "RINNOVAMENTO IT-DINI", "POP-SVP-PRI-UD-PRODI"],
           "polo": ["FORZA ITALIA", "ALLEANZA NAZIONALE", "CCD-CDU"], "lega_autonoma": ["LEGA NORD"],
           "popolari": ["POP-SVP-PRI-UD-PRODI"]},
    2001: {"sinistra": ["DEMOCRATICI SINISTRA", "LA MARGHERITA", "IL GIRASOLE", "COMUNISTI ITALIANI", "PAESE NUOVO"],
           "polo": ["FORZA ITALIA", "ALLEANZA NAZIONALE", "CCD-CDU", "LEGA NORD", "NUOVO PSI", "ABOLIZIONE SCORPORO"],
           "prc_autonoma": ["RIFONDAZIONE COMUNISTA"], "popolari": ["LA MARGHERITA"]},
}
SYMBOLS = {
    1994: {"sinistra": ["PROGRESSISTI"], "polo": ["FORZA ITALIA", "LEGA NORD", "CENTRO CRIST.DEM.", "UNIONE DI CENTRO"],
           "an_autonoma": ["ALLEANZA NAZIONALE"], "centro": ["PATTO PER L'ITALIA"]},
    1996: {"sinistra": ["L'ULIVO"], "polo": ["POLO PER LE LIBERTA'"], "lega_autonoma": ["LEGA NORD"]},
    2001: {"sinistra": ["L'ULIVO"], "polo": ["CASA DELLE LIBERTA'"]},
}
CLASSES = ["sinistra", "polo", "an_autonoma", "centro", "lega_autonoma", "prc_autonoma", "popolari"]


def number(values):
    return pd.to_numeric(values.astype(str).str.strip().str.replace(",", ".", regex=False), errors="raise")


def archive(path, date):
    with ZipFile(path) as source:
        candidate, tally, party = [
            pd.read_csv(source.open(name), sep=";", encoding="cp1252", keep_default_na=False, dtype=str)
            for name in (f"Camera_{date}_Uninom_Cand&Contr.txt", f"Camera_{date}_Uninom_Scrutini.txt",
                         f"camera-{date}_Proporzionale.txt")
        ]
    party = party.rename(columns=dict(zip(["CIRCOSCRIZIONE", "COLLEGIO", "COMUNE"], SEAT, strict=True)))
    frames = []
    for frame in [candidate, tally, party]:
        part = frame.loc[frame.circ.isin(CIRC)].copy()
        part[SEAT] = part[SEAT].apply(lambda s: s.str.strip().str.upper())
        frames.append(part)
    return frames


def electoral_seats(path, year):
    candidates, official, lists = archive(path, DATES[year])
    identities = SEAT + ["cognome", "nome", "datanascita", "luogonascita"]
    code = {symbol: name for name, symbols in SYMBOLS[year].items() for symbol in symbols}
    candidates["voti"] = number(candidates.TOTVOTI)
    candidates["classe"] = candidates.descrcontrass.map(code)
    joined = candidates.groupby(identities, as_index=False).agg(
        voti=("voti", "first"), conteggi=("voti", "nunique"), classi=("classe", "nunique"), classe=("classe", "first"))
    joined["candidatura_coerente"] = joined.conteggi.eq(1) & joined.classi.le(1)
    for family in CLASSES:
        joined[f"u_{family}"] = joined.voti.where(joined.classe.eq(family), 0)
        lists[f"p_{family}"] = number(lists.VOTI_LISTA).where(lists.LISTA.isin(LISTS[year].get(family, [])), 0)
    lists["p_validi"] = number(lists.VOTI_LISTA)
    for column in ("VOTIVALIDI", "elettoritot", "NUMVOTANTITOTALI"):
        official[column] = number(official[column])
    official = official.rename(columns={"VOTIVALIDI": "u_validi", "elettoritot": "elettori", "NUMVOTANTITOTALI": "u_votanti"})
    lists["p_elettori"] = number(lists.ELETTORI)
    lists["p_votanti"] = number(lists.VOTANTI)
    u = joined.groupby(SEAT, as_index=False).agg(
        **{f"u_{family}": (f"u_{family}", "sum") for family in CLASSES},
        u_totale_controllo=("voti", "sum"), candidati_coerenti=("candidatura_coerente", "all"),
    )
    p = lists.groupby(SEAT, as_index=False).agg(
        **{name: (name, "sum") for name in ["p_validi"] + [f"p_{family}" for family in CLASSES]},
        p_elettori=("p_elettori", "first"), p_votanti=("p_votanti", "first"),
        p_registri=("p_elettori", "nunique"), p_registri_votanti=("p_votanti", "nunique"),
    )
    paired = official.merge(u, on=SEAT, how="outer", validate="one_to_one").merge(p, on=SEAT, how="outer", validate="one_to_one")
    paired["coerente"] = (
        paired.u_validi.eq(paired.u_totale_controllo) & paired.candidati_coerenti.eq(True)
        & paired.p_registri.eq(1) & paired.p_registri_votanti.eq(1) & paired.elettori.eq(paired.p_elettori)
        & paired.u_validi.gt(0) & paired.p_validi.gt(0) & paired.u_validi.le(paired.u_votanti) & paired.p_validi.le(paired.p_votanti)
        & paired.u_votanti.le(paired.elettori) & paired.p_votanti.le(paired.elettori)
    )
    paired["anno"] = year
    return paired


def geography():
    route = pd.read_csv(ADMIN / "elaborati/raccordo-territoriale.csv", dtype={"istat2026": str}).dropna(subset=["istat2026"])
    areas = pd.read_csv(REPO / "Ricerca/2026-12-03_cluster/comuni.csv", dtype={"istat": str}).set_index("istat")
    aliases = pd.concat([route[["DESCRIZIONE_COMUNE", "istat2026"]].set_axis(["nome", "istat"], axis=1),
                         areas.Comune.rename_axis("istat").reset_index().rename(columns={"Comune": "nome"})], ignore_index=True)
    aliases["nome"] = aliases.nome.map(town_key)
    aliases["macroregione"] = np.where(aliases.istat.str.startswith("003"), "PIEMONTE", "LOMBARDIA")
    aliases = aliases.drop_duplicates()
    aliases = aliases[~aliases.duplicated(["nome", "macroregione"], keep=False)]
    return aliases, areas


def municipal(paired, aliases, areas):
    paired["macroregione"] = paired.circ.str.split().str[0]
    paired["nome"] = paired.comune.str.replace(r"^MILANO\s*([0-9]+|[IVX]+)$", "MILANO", regex=True).map(town_key)
    keyed = paired.merge(aliases, on=["nome", "macroregione"], how="inner", validate="many_to_one")
    # Both 1994 files abbreviate the town name. The list total must still match the atlas.
    monticello = paired.query('anno == 1994 and circ == "LOMBARDIA 2" and coll == "MERATE" and comune == "MONTICELLO"')
    assert len(monticello) == 1
    keyed = pd.concat([keyed, monticello.assign(istat="097054")], ignore_index=True)
    keyed = keyed[keyed.istat.isin(areas.index)].copy()
    keyed["collegio"] = keyed.circ + " / " + keyed.coll
    numeric = ["p_validi", "u_validi", "elettori", "p_votanti", "u_votanti"] + [f"{b}_{f}" for b in "pu" for f in CLASSES]
    counts = keyed.groupby(["anno", "istat"])[numeric].sum(min_count=1)
    checks = keyed.groupby(["anno", "istat"]).agg(coerente=("coerente", "all"), collegi=("collegio", "nunique"))
    votes = pd.read_csv(ATLAS / "voti-di-lista-1946-2024.csv", sep=";", dtype={"Codice Istat": str})
    elections = votes[votes.elezione.isin([f"camera_{year}" for year in DATES])].copy()
    elections["anno"] = elections.elezione.str[-4:].astype(int)
    atlas = elections.groupby(["anno", "Codice Istat"]).voti.sum().rename("p_validi_atlante")
    atlas.index = atlas.index.set_names(["anno", "istat"])
    audit = checks.join(counts[["p_validi", "u_validi"]]).join(atlas, how="outer")
    audit["parti_coerenti"] = audit.coerente.eq(True) & audit.p_validi.eq(audit.p_validi_atlante)
    complete = audit[audit.parti_coerenti].groupby("istat").size()
    complete = complete[complete.eq(len(DATES))].index
    audit["pannello_comune"] = audit.parti_coerenti & audit.index.get_level_values("istat").isin(complete)
    return keyed, numeric, counts.loc[audit[audit.pannello_comune].index], audit


def metrics(counts):
    result = counts.copy()
    for ballot in "pu":
        left = result[f"{ballot}_sinistra"]
        right = result[f"{ballot}_polo"] + result[f"{ballot}_an_autonoma"]
        independent_league = result[f"{ballot}_lega_autonoma"]
        valid = result[f"{ballot}_validi"]
        result[f"{ballot}_sx_pct"] = 100 * left / valid
        result[f"{ballot}_dx_pct"] = 100 * right / valid
        result[f"{ballot}_lega_ind_pct"] = 100 * independent_league / valid
        result[f"{ballot}_saldo_pp"] = 100 * (left - right) / valid
        result[f"{ballot}_saldo_con_lega_pp"] = 100 * (left - right - independent_league) / valid
        result[f"{ballot}_saldo_su_elettori_pp"] = 100 * (left - right) / result.elettori
    result["differenza_saldi_pp"] = result.u_saldo_pp - result.p_saldo_pp
    result["differenza_saldi_su_elettori_pp"] = result.u_saldo_su_elettori_pp - result.p_saldo_su_elettori_pp
    result["differenza_sinistra_pp"] = result.u_sx_pct - result.p_sx_pct
    result["differenza_destra_pp"] = result.u_dx_pct - result.p_dx_pct
    result["differenza_con_prc_2001_pp"] = result.differenza_saldi_pp - 100 * result.p_prc_autonoma / result.p_validi
    other = result.u_validi - result.u_sinistra - result.u_polo - result.u_an_autonoma - result.u_centro - result.u_lega_autonoma
    result["sinistra_prima_inequivoca"] = result.u_sinistra.gt(pd.concat([result.u_polo, result.u_an_autonoma, result.u_centro,
                                                                        result.u_lega_autonoma, other], axis=1).max(axis=1))
    return result


def group_results(counts, areas):
    groups = {"Dieci province": areas.index, "Dieci province senza Milano": areas.index[areas.Comune.ne("Milano")]}
    groups.update({name: areas.index[areas[name]] for name in ["Meratese", "Vimercatese", "Brianza centrale allargata", "Brianza centrale (9)"]})
    groups.update({name: areas.index[areas.Comune.eq(name)] for name in ["Merate", "Olgiate Molgora", "Vimercate", "Montevecchia", "Milano", "Monza", "Seregno", "Busto Arsizio"]})
    rows = []
    for name, ids in groups.items():
        subset = counts[counts.index.get_level_values("istat").isin(ids)]
        groupsum = subset.groupby("anno").sum()
        summary = metrics(groupsum).assign(territorio=name, comuni=subset.groupby("anno").size())
        summary["comuni_sinistra_prima_inequivoca"] = metrics(subset).groupby("anno").sinistra_prima_inequivoca.sum()
        rows.append(summary)
    return pd.concat(rows).reset_index().set_index(["territorio", "anno"])


def references(groups):
    rows = []
    cols = ["p_saldo_pp", "u_saldo_pp", "u_saldo_con_lega_pp", "differenza_saldi_pp", "differenza_saldi_su_elettori_pp",
            "differenza_sinistra_pp", "differenza_destra_pp", "differenza_con_prc_2001_pp"]
    for place in groups.index.get_level_values("territorio").unique():
        for ref in ["Dieci province", "Dieci province senza Milano", "Brianza centrale allargata", "Brianza centrale (9)"]:
            values = groups.loc[place, cols] - groups.loc[ref, cols]
            rows.append(values.assign(territorio=place, riferimento=ref))
    return pd.concat(rows).reset_index()


def same_district(keyed, numeric, matched, areas):
    active = keyed[keyed.istat.isin(matched)].copy()
    targets = {"Meratese": areas.index[areas.Meratese]}
    targets.update({area: areas.index[areas.Comune.eq(area)] for area in
                    ["Olgiate Molgora", "Merate", "Vimercate", "Montevecchia"]})
    rows = []
    for name, members in targets.items():
        for (year, district), part in active.groupby(["anno", "collegio"]):
            belongs = part.istat.isin(members)
            focus, donor = part[belongs], part[~belongs]
            if focus.empty or donor.empty:
                continue
            a = metrics(focus[numeric].sum().to_frame().T).iloc[0]
            b = metrics(donor[numeric].sum().to_frame().T).iloc[0]
            rows.append(dict(anno=year, collegio=district, territorio=name, comuni_territorio=focus.istat.nunique(),
                             altri_comuni=donor.istat.nunique(), territorio_voti_validi=a.u_validi, altri_voti_validi=b.u_validi,
                             saldo_uninominale_territorio=a.u_saldo_pp, saldo_uninominale_altri=b.u_saldo_pp,
                             differenza_uninominale=a.u_saldo_pp - b.u_saldo_pp, differenza_proporzionale=a.p_saldo_pp - b.p_saldo_pp,
                             differenza_tra_schede=a.differenza_saldi_pp - b.differenza_saldi_pp,
                             differenza_tra_schede_su_elettori=a.differenza_saldi_su_elettori_pp - b.differenza_saldi_su_elettori_pp,
                             differenza_tra_schede_con_prc_2001=a.differenza_con_prc_2001_pp - b.differenza_con_prc_2001_pp))
    return pd.DataFrame(rows)


def college_totals(paired, numeric):
    focal = paired[(paired.circ.eq("LOMBARDIA 2") & paired.coll.eq("MERATE"))
                   | (paired.circ.eq("LOMBARDIA 1") & paired.coll.eq("VIMERCATE"))]
    assert focal.coerente.all()
    grouped = focal.groupby(["anno", "circ", "coll"])[numeric].sum()
    return metrics(grouped).reset_index()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("archivi", type=Path, help="Cartella contenente i tre ZIP ministeriali della Camera")
    args = parser.parse_args()
    manifest = pd.read_csv(REPO / "Ricerca/2026-12-03_meccanismi/fonti-elezioni.csv").set_index("file")
    pairs = []
    for year, date in DATES.items():
        path = args.archivi / f"camera-{date}.zip"
        if sha256(path.read_bytes()).hexdigest() != manifest.at[path.name, "sha256_o_errore"]:
            raise ValueError(f"Archivio diverso dalla versione verificata: {path.name}")
        pairs.append(electoral_seats(path, year))
    aliases, areas = geography()
    paired = pd.concat(pairs, ignore_index=True)
    keyed, numeric, counts, audit = municipal(paired, aliases, areas)
    groups = group_results(counts, areas)
    municipal_scores = metrics(counts).reset_index().join(areas[["Comune", "Provincia"]], on="istat")
    matched = counts.index.get_level_values("istat").unique()
    for filename, frame in {
        "raccordo-comunale.csv": audit.reset_index(), "due-schede-comuni.csv": municipal_scores,
        "due-schede-territori.csv": groups.reset_index(), "scarti-territoriali.csv": references(groups),
        "confronti-stesso-collegio.csv": same_district(keyed, numeric, matched, areas),
        "collegi-merate-e-vimercate.csv": college_totals(paired, numeric),
    }.items():
        frame.to_csv(HERE / filename, index=False, float_format="%.6f")


if __name__ == "__main__":
    main()
