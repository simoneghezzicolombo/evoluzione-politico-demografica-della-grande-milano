from collections import Counter
import io
import zipfile

import numpy as np
import pandas as pd

from base import ROOT, BASE, OUT, TOWNS, REFORM, locate, PROV_BY_NAME, norm, read_csv, resolve_party
from analisi import memberships, save


def historical_codes():
    cross = read_csv(OUT / "raccordo-territoriale.csv")
    cross = cross[cross.istat2026.ne("")]
    groups = cross.groupby("ISTAT_CODICE_COMUNE").istat2026.agg(lambda x: sorted(set(x)))
    return {code: targets[0] for code, targets in groups.items() if len(targets) == 1}


def census_codes(y, kind):
    archive = ROOT / "originali" / f"dati-{kind}_{y}.zip"
    with zipfile.ZipFile(archive) as source:
        for reg in ("01", "03"):
            piece = [n for n in source.namelist() if f"R{reg}_" in n and
                     (kind == "cpa" or y == 1991 or "CISu" in n)]
            name, = piece
            yield io.BytesIO(source.read(name))


def census_population(codes):
    items = []
    for year, manufacturing, occupied in ((1991, "P74", "P63"), (2001, "P70", "P61")):
        cols = ["PRO_COM", "P1", "P3", "P46", "P47", manufacturing, occupied]
        for data in census_codes(year, "cpa"):
            rows = pd.read_excel(data, usecols=cols)
            rows = rows.rename(columns=dict(zip(cols, ["codice", "residenti", "donne", "residenti_istruzione",
                                                      "terziario_istruzione", "residenti_manifattura",
                                                      "residenti_base_manifattura"])))
            code = pd.to_numeric(rows.pop("codice"), errors="coerce").astype("Int64").astype("string").str.zfill(6)
            rows["istat2026"] = code.map(codes)
            for column in rows.columns.drop("istat2026"):
                rows[column] = pd.to_numeric(rows[column], errors="coerce")
            years = rows.groupby("istat2026", as_index=False).sum(numeric_only=True, min_count=1)
            years["anno"] = year
            items.append(years)
    long = pd.concat(items).groupby(["istat2026", "anno"], as_index=False).sum(numeric_only=True, min_count=1)
    long["quota_donne_residenti"] = long.donne.div(long.residenti)
    long["quota_istruzione_terziaria"] = long.terziario_istruzione.div(long.residenti_istruzione)
    long["quota_residenti_manifattura"] = long.residenti_manifattura.div(long.residenti_base_manifattura)
    save(long, "censimento-popolazione")
    return long


def industry(codes):
    items = []
    for year, fields in ((1991, [(3, 9), (16, 19), (26, 33), (33, 40)]),
                         (2001, [(2, 8), (15, 18), (21, 29), (29, 36)])):
        names = ["codice", "ateco", "unita_locali_imprese", "addetti_locali_imprese"]
        for data in census_codes(year, "cis"):
            frame = pd.read_fwf(data, colspecs=fields, names=names, dtype=str, encoding="cp1252")
            frame["istat2026"] = frame.codice.map(codes)
            frame = frame.dropna(subset=["istat2026", "ateco"]).copy()
            frame["ateco_divisione"] = pd.to_numeric(frame.ateco.str.zfill(3).str[:2], errors="coerce")
            frame["unita_locali_imprese"] = pd.to_numeric(frame.unita_locali_imprese, errors="coerce")
            frame["addetti_locali_imprese"] = pd.to_numeric(frame.addetti_locali_imprese, errors="coerce")
            frame["addetti_manifattura"] = frame.addetti_locali_imprese.where(frame.ateco_divisione.between(15, 37), 0)
            totals = frame.groupby("istat2026", as_index=False)[names[2:] + ["addetti_manifattura"]].sum(min_count=1)
            totals["anno"] = year
            items.append(totals)
    long = pd.concat(items).groupby(["istat2026", "anno"], as_index=False).sum(numeric_only=True, min_count=1)
    long["quota_addetti_manifattura"] = long.addetti_manifattura.div(long.addetti_locali_imprese)
    save(long, "censimento-industria")
    return long


def coalition_rows():
    lists = pd.read_csv(OUT / "liste-comunali.csv", dtype={"istat2026": str}).dropna(subset=["COGNOME"])
    lists["nominativo"] = (lists.COGNOME + " " + lists.NOME.fillna("")).map(norm)
    lists["LISTA"] = lists.LISTA.str.strip()
    lists["classificazione_lista"] = lists.LISTA.map(resolve_party)
    first = lists[lists.turno.eq(1)]
    candidates = pd.read_csv(OUT / "candidati-sindaco.csv", dtype={"istat2026": str})
    keys = ["istat2026", "PROVINCIA", "COMUNE", "data", "nominativo"]
    candidates["nominativo"] = (candidates.COGNOME + " " + candidates.NOME.fillna("")).map(norm)
    grouped = first.groupby(keys, as_index=False).agg(
        liste_collegate=("LISTA", lambda s: " | ".join(sorted(set(s)))),
        classificazioni=("classificazione_lista", lambda s: " | ".join(sorted(set(s)))),
        n_liste=("LISTA", "nunique"))
    winners = candidates[candidates.ELETTO.fillna("").str.strip().eq("S")].sort_values("turno")
    winners = winners.drop_duplicates(keys, keep="last").merge(grouped, on=keys, how="left", validate="m:1")
    winners["livello_evidenza"] = np.where(winners.n_liste.notna(), "collegamenti dichiarati in Eligendo",
                                          "collegamenti non disponibili")
    winners["orientamento_coalizione"] = "non classificato"
    for label in ("centrosinistra esplicito", "centrodestra esplicito"):
        winners.loc[winners.classificazioni.fillna("").str.contains(label), "orientamento_coalizione"] = label
    manual = read_csv(ROOT / "fonti-civiche-casi.csv")
    winners = winners.merge(manual, on=["istat2026", "data"], how="left", validate="m:1")
    save(winners, "coalizioni-sindaci-eletti")
    labels = lists.merge(winners[keys + ["orientamento_coalizione", "orientamento_verificato", "fonte", "certezza"]],
                         on=keys, how="left", validate="m:1")
    labels["orientamento_coalizione"] = labels.orientamento_coalizione.fillna("non classificato")
    save(labels.drop_duplicates(), "civiche-e-liste-con-evidenza")
    return winners


def temporal_context(pop, econ, codes):
    profile = read_csv(BASE / "contesto-comunale.csv", sep=";").rename(columns={"Codice Istat": "istat2026"})
    take = ["istat2026", "Verso Milano per lavoro (%) 1991", "Verso Milano per lavoro (%) 2001",
            "Verso Milano per lavoro (%) 2011", "% diretti a Milano fra quelli fuori comune",
            "Residenti al censimento 1981", "Residenti al censimento 1991", "Residenti al censimento 2001",
            "Saldo interno 2021 per mille"]
    profile = profile[take].replace("", np.nan).copy()
    for col in take[1:]:
        profile[col] = pd.to_numeric(profile[col], errors="coerce")
    profile["crescita_81_91"] = (profile[take[6]] / profile[take[5]] - 1) * 100
    profile["crescita_91_01"] = (profile[take[7]] / profile[take[6]] - 1) * 100
    profile["log_pop_1991"] = np.log(profile[take[6]].where(profile[take[6]].gt(0)))
    migration = read_csv(BASE / "bilanci-1991-2001-province-storiche.csv", sep=";")
    migration["istat2026"] = migration["Codice Istat storico"].map(codes)
    migration["Valore"] = pd.to_numeric(migration.Valore, errors="coerce")
    m = migration[migration.Indicatore.eq("INTNETMIGR") & migration.Anno.isin(["1991", "1992"])]
    m = m.groupby(["istat2026", "Anno"]).Valore.sum(min_count=1).unstack().reindex(columns=["1991", "1992"])
    profile["saldo_interno_91_92_per_mille"] = profile.istat2026.map(m.sum(axis=1, min_count=2)).div(profile[take[6]])*1000

    generated = [
        (pop, "quota_istruzione_terziaria", "pop_istruzione_terziaria"),
        (pop, "quota_donne_residenti", "pop_donne"),
        (pop, "quota_residenti_manifattura", "pop_manifattura"),
        (econ, "quota_addetti_manifattura", "addetti_manifattura"),
    ]
    for p, col, prefix in generated:
        wide = p.pivot(index="istat2026", columns="anno", values=col)
        for year in (1991, 2001):
            profile[f"{prefix}_{year}"] = profile.istat2026.map(wide[year])

    r = pd.read_csv(OUT / "referendum-storici.csv", dtype={"istat2026": str})
    r["validi"] = r.NUMVOTISI + r.NUMVOTINO
    r["quesito_norm"] = r.QUESITO.map(norm)
    for query, label in (("DIVORZIO", "divorzio_1974"), ("PROPOSTA MOVIMENTO PER LA VITA", "aborto_1981_mpv"),
                         ("PROPOSTA RADICALE", "aborto_1981_radicale")):
        sums = r[r.quesito_norm.str.contains(query)].groupby("istat2026")[["NUMVOTISI", "validi"]].sum(min_count=1)
        profile[f"si_{label}"] = profile.istat2026.map(sums.NUMVOTISI.div(sums.validi).mul(100))
    profiles = memberships(profile, "istat2026")
    by_area = profiles.drop(columns="istat2026").groupby("area", as_index=False).mean(numeric_only=True)
    save(by_area, "contesto-medie-comunali")
    return profile


def vote_context(profile):
    vote = pd.read_csv(BASE / "voto-comunale-1946-2024.csv", sep=";", dtype={"Codice Istat": str}).rename(
        columns={"Codice Istat": "istat2026"})
    vote["anno"] = vote.elezione.str[-4:].astype(int)
    vote["saldo"] = 100 * (vote.sinistre - vote.destre) / vote.validi
    vote["lega_quota"] = 100 * vote.lega / vote.validi
    vote["dc_quota"] = 100 * vote.dc / vote.validi
    vote["famiglia"] = vote.elezione.str.rsplit("_", n=1).str[0]
    areas = memberships(vote, "istat2026")
    group = areas.groupby(["area", "anno", "famiglia"], as_index=False).agg(
        comuni=("istat2026", "nunique"), validi=("validi", "sum"), lega=("lega", "sum"),
        dc=("dc", "sum"), sinistre=("sinistre", "sum"), destre=("destre", "sum"))
    group["quota_lega"] = 100 * group.lega / group.validi
    group["quota_dc"] = 100 * group.dc / group.validi
    group["saldo_sinistre_destre"] = (100 * (group.sinistre - group.destre) / group.validi).where(group.anno.ge(1994))
    reference = group[group.area.eq("Dieci province")].set_index(["anno", "famiglia"]).saldo_sinistre_destre
    group["saldo_relativo_dieci_province"] = group.saldo_sinistre_destre - group.set_index(["anno", "famiglia"]).index.map(reference)
    save(group, "voto-per-area")
    camera = vote[vote.famiglia.eq("camera")]
    saldi = camera.pivot(index="istat2026", columns="anno", values="saldo")
    for year in (1994, 1996, 2001, 2006, 2022):
        profile[f"saldo_camera_{year}"] = profile.istat2026.map(saldi[year])
    past = camera[camera.anno.eq(1992)].set_index("istat2026")
    profile["dc_1992"] = profile.istat2026.map(past.dc_quota)
    profile["lega_1992"] = profile.istat2026.map(past.lega_quota)
    return profile


def associations(profile):
    elections = pd.read_csv(OUT / "comune-elezione-anagrafe.csv", parse_dates=["data_elezione"],
                            dtype={"istat2026": str})
    first = elections[elections.dopo_legge_81].sort_values("data_elezione").drop_duplicates("sede_storica")
    valid = first[first.data_elezione.dt.year.le(1998)].copy()
    reference = valid.groupby("istat2026", as_index=False).agg(
        n_enti_primo_rinnovo=("sede_storica", "nunique"), primo_rinnovo=("data_elezione", "min"),
        ultimo_primo_rinnovo=("data_elezione", "max"), quota_coorti_pre1993=("quota_coorti_pre1993", "mean"),
        quota_civiche_anonime=("quota_civiche_anonime", "mean"), quota_donne=("quota_donne", "mean"),
        quota_laureati=("quota_laureati", "mean"))
    work = profile.merge(reference, on="istat2026", how="left", validate="1:1").merge(
        TOWNS[["istat2026", "comune2026", "provincia2026"]], on="istat2026", validate="1:1")
    work["ricambio_osservato_pp"] = (1-work.quota_coorti_pre1993)*100
    work["civiche_anonime_pp"] = work.quota_civiche_anonime*100
    save(work, "comune-analisi-integrata")
    specs = [("prima del 2001", 1996, 2001, "1996-04-21"), ("prima del 2006", 2001, 2006, "2001-05-13")]
    rows = []
    regressors = ["ricambio_osservato_pp", "civiche_anonime_pp", "crescita_81_91",
                  "saldo_interno_91_92_per_mille", "Verso Milano per lavoro (%) 1991",
                  "dc_1992", "lega_1992", "log_pop_1991", "addetti_manifattura_1991"]
    for period, base, outcome, cutoff in specs:
        eligible = work[work.ultimo_primo_rinnovo.lt(cutoff)].copy()
        eligible["variazione_saldo"] = eligible[f"saldo_camera_{outcome}"] - eligible[f"saldo_camera_{base}"]
        columns = regressors + [f"saldo_camera_{base}"]
        for scope, dataset in [("tutti", eligible), ("senza capoluoghi", eligible[
                ~eligible.comune2026.isin(TOWNS.provincia2026.unique()) & eligible.comune2026.ne("Monza")])]:
            frame = dataset[columns + ["variazione_saldo", "provincia2026"]].dropna()
            x = frame[columns]
            x = (x - x.mean()) / x.std()
            provincial = pd.get_dummies(frame.provincia2026, drop_first=True, dtype=float)
            mat = pd.concat([x, provincial], axis=1)
            y = frame.variazione_saldo.to_numpy()
            beta = np.linalg.lstsq(np.c_[np.ones(len(mat)), mat.to_numpy()], y, rcond=None)[0]
            omitted = []
            for province in frame.provincia2026.unique():
                keep = frame.provincia2026.ne(province)
                omitted.append(np.linalg.lstsq(np.c_[np.ones(keep.sum()), mat.loc[keep].to_numpy()],
                                               y[keep.to_numpy()], rcond=None)[0])
            for i, col in enumerate(columns, 1):
                vals = [b[i] for b in omitted]
                rows.append(dict(periodo=period, campione=scope, n=len(frame), indicatore=col,
                                 associazione_pp_per_sd=beta[i], min_esclusione_provincia=min(vals),
                                 max_esclusione_provincia=max(vals)))
    save(pd.DataFrame(rows), "associazioni-esplorative")


def main():
    codes = historical_codes()
    pop = census_population(codes)
    ind = industry(codes)
    coalition_rows()
    profile = temporal_context(pop, ind, codes)
    associations(vote_context(profile))
    print("Censimenti", pop.groupby("anno").istat2026.nunique().to_dict(),
          "industria", ind.groupby("anno").istat2026.nunique().to_dict())


if __name__ == "__main__":
    main()
