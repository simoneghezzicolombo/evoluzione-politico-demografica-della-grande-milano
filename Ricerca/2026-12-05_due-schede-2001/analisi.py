"""Match same-day parliamentary and mayoral candidate returns on the historical town."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import re
import unicodedata
from zipfile import ZipFile

import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
LOCAL = REPO / "Basi di lavoro/Amministratori locali/elaborati"
DAY = "2001-05-13"
KEY = ["istat2026", "PROVINCIA", "COMUNE"]
SOURCE_SHA256 = "86497957a7b6636fbfbee1992e561c67e6190093beb47687ba9344b1b979f474"
CIRC = dict.fromkeys(["BERGAMO", "COMO", "LECCO", "VARESE"], "LOMBARDIA 2")
CIRC.update(dict.fromkeys(["CREMONA", "LODI", "PAVIA"], "LOMBARDIA 3"))
CIRC.update({"MILANO": "LOMBARDIA 1", "NOVARA": "PIEMONTE 2", "MONZA E DELLA BRIANZA": "LOMBARDIA 1"})
SX = "centrosinistra o lista dell’Ulivo"
DX = "centrodestra o lista della CdL"
OTHER = "altra lista politica esplicita"
UNKNOWN = "orientamento indeterminato"
LABELS = [SX, DX, OTHER, UNKNOWN]


def canonical(value):
    value = unicodedata.normalize("NFKD", str(value).upper())
    return re.sub(r"[^A-Z0-9]", "", value)


def numerics(series):
    return pd.to_numeric(series.astype(str).str.replace(",", ".", regex=False)).astype(int)


def parliament(path):
    if sha256(path.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("Il file della Camera non coincide con la versione Eligendo verificata")
    with ZipFile(path) as archive:
        raw = pd.read_csv(archive.open("Camera_20010513_Uninom_Cand&Contr.txt"), sep=";", encoding="cp1252")
        audit = pd.read_csv(archive.open("Camera_20010513_Uninom_Scrutini.txt"), sep=";", encoding="cp1252")
    key = ["circ", "coll", "comune"]
    raw = raw[raw.circ.isin(set(CIRC.values()))].copy()
    audit = audit[audit.circ.isin(set(CIRC.values()))].copy()
    raw["voti"] = numerics(raw.TOTVOTI)
    raw["ulivo"] = raw.voti.where(raw.descrcontrass.eq("L'ULIVO"), 0)
    raw["cdl"] = raw.voti.where(raw.descrcontrass.eq("CASA DELLE LIBERTA'"), 0)
    assert not raw.duplicated(key + ["cognome", "nome", "descrcontrass"]).any()
    vote = raw.groupby(key)[["voti", "ulivo", "cdl"]].sum().reset_index()
    for column in ["elettoritot", "NUMVOTANTITOTALI", "VOTIVALIDI"]:
        audit[column] = numerics(audit[column])
    units = audit.merge(vote, on=key, how="outer", validate="one_to_one", indicator=True)
    units["camera_conti_coerenti"] = units._merge.eq("both") & units.VOTIVALIDI.eq(units.voti)
    milan = units.circ.eq("LOMBARDIA 1") & units.comune.str.fullmatch(r"Milano\s+\d+", case=False)
    assert milan.sum() == 11 and units.loc[milan, "comune"].str.upper().eq(units.loc[milan, "coll"].str.upper()).all()
    units["comune_link"] = units.comune.mask(milan, "Milano").map(canonical)
    by_place = units.groupby(["circ", "comune_link"], as_index=False).agg(
        camera_comune=("comune", lambda x: " · ".join(sorted(x.dropna().unique()))),
        camera_collegi=("coll", lambda x: " · ".join(sorted(x.dropna().unique()))),
        camera_n_collegi=("coll", "nunique"), camera_n_nomi=("comune", "nunique"),
        camera_elettori=("elettoritot", "sum"), camera_votanti=("NUMVOTANTITOTALI", "sum"),
        camera_validi=("VOTIVALIDI", "sum"), camera_voti_ulivo=("ulivo", "sum"),
        camera_voti_cdl=("cdl", "sum"), camera_conti_coerenti=("camera_conti_coerenti", "all"),
    )
    return by_place


def affiliation(labels):
    left = {"LULIVO", "DEMOCRATICISINISTRA", "LAMARGHERITA", "SDILAMARGHERITA"}
    right = {"FORZAITALIA", "ALLEANZANAZIONALE"}
    distinct = {"LEGANORD", "RIFONDAZIONECOMUNISTA", "COMUNISTIITALIANI",
                "COMUNISTIITCIVICA", "LISTADIPIETRO", "DEMOCRAZIAEUROPEA", "CENTRO", "SINISTRA",
                "FIAMMATRICOLORE", "FORZANUOVA", "PARTUMANISTA", "MOVSOCTRICOLORE", "PARTITOPENSIONATI"}
    keys = {canonical(label) for label in labels}
    l = any(key.startswith("CENSIN") for key in keys) or bool(keys & left)
    r = any(key.startswith("CENDES") for key in keys) or bool(keys & right)
    if l != r:
        return SX if l else DX
    if keys and keys <= distinct:
        return OTHER
    return UNKNOWN


def mayoral():
    candidate_key = KEY + ["data", "turno", "COGNOME", "NOME"]
    raw = pd.read_csv(LOCAL / "candidati-sindaco.csv", dtype={"istat2026": str}, keep_default_na=False)
    raw.voti_candidato = pd.to_numeric(raw.voti_candidato, errors="coerce")
    raw = raw[raw.data.le(DAY)].copy()
    raw["candidato_key"] = (raw.COGNOME + " " + raw.NOME).map(canonical)
    assert not raw[raw.data.eq(DAY)].duplicated(candidate_key).any()
    prior = raw.query("'1993-03-28' <= data < @DAY and ELETTO == 'S'").copy()
    single_winner = prior.groupby(KEY + ["data"]).candidato_key.transform("nunique").eq(1)
    prior = prior[single_winner].sort_values("data").drop_duplicates(KEY, keep="last")
    prior = prior[KEY + ["data", "candidato_key"]].rename(columns={"data": "data_precedente_sindaco",
                                                                  "candidato_key": "precedente_key"})
    current = raw.query("data == @DAY and turno == 1").copy()
    candidate_lists = pd.read_csv(LOCAL / "liste-comunali.csv", dtype={"istat2026": str}, keep_default_na=False)
    labels = candidate_lists.query("data == @DAY and turno == 1").groupby(candidate_key).LISTA.agg(
        lambda s: tuple(sorted({item for item in s if item.strip()})))
    current = current.join(labels.rename("liste"), on=candidate_key)
    current["liste"] = current.liste.map(lambda value: value if isinstance(value, tuple) else ())
    current["classe"] = current.liste.map(affiliation)
    current["vincitore"] = current.ELETTO.eq("S")
    summary = current.groupby(KEY, as_index=False).agg(
        comunali_validi=("voti_candidato", "sum"), comunali_candidati=("voti_candidato", "size"),
        comunali_mancanti=("voti_candidato", lambda x: x.isna().sum()),
        comunali_non_collegati=("liste", lambda x: x.map(len).eq(0).sum()),
        comunali_eletto_primo_turno=("vincitore", "sum"),
    )
    components = current.pivot_table(index=KEY, columns="classe", values="voti_candidato", aggfunc="sum", fill_value=0)
    components = components.reindex(columns=LABELS, fill_value=0).rename(columns=dict(zip(
        LABELS, ["comunali_voti_csx", "comunali_voti_cdx", "comunali_voti_altre", "comunali_voti_indeterminati"], strict=True)))
    summary = summary.join(components, on=KEY)
    assert summary[components.columns].sum(axis=1).eq(summary.comunali_validi).all()
    leaders = current.sort_values("voti_candidato", ascending=False).groupby(KEY, as_index=False).head(2)
    leaders["rank"] = leaders.groupby(KEY).cumcount()
    first = leaders[leaders["rank"].eq(0)].copy()
    first["comunali_liste_primo"] = first.liste.map(" + ".join)
    first = first.merge(prior, on=KEY, how="left", validate="one_to_one")
    first["comunali_sindaco_confermato"] = first.candidato_key.eq(first.precedente_key).astype("boolean")
    observable = first.precedente_key.notna() & first.vincitore
    first.loc[~observable, "comunali_sindaco_confermato"] = pd.NA
    first = first[KEY + ["voti_candidato", "classe", "comunali_liste_primo", "vincitore", "data_precedente_sindaco",
                         "comunali_sindaco_confermato"]].rename(columns={"voti_candidato": "comunali_voti_primo",
                                                                        "classe": "comunali_classe_primo"})
    second = leaders[leaders["rank"].eq(1)][KEY + ["voti_candidato"]].rename(columns={"voti_candidato": "comunali_voti_secondo"})
    turnout = pd.read_csv(LOCAL / "comune-elezione-eligendo-aggregata.csv", dtype={"istat2026": str}).query("data == @DAY and turno == 1")
    scrut = turnout[KEY + ["elettori", "votanti", "conflitto_elettori", "conflitto_votanti"]].rename(
        columns={"elettori": "comunali_elettori", "votanti": "comunali_votanti"})
    return summary.merge(first, on=KEY, validate="one_to_one").merge(second, on=KEY, how="left", validate="one_to_one").merge(
        scrut, on=KEY, how="left", validate="one_to_one")


def attach_cohorts(frame):
    records = pd.read_csv(LOCAL / "comune-elezione-anagrafe.csv", dtype={"istat2026": str})
    records = records[records.data_elezione.isin([DAY, "2001-05-14"]) & records.primo_anno_osservato.eq(2001)].copy()
    records["comune_link"] = records.sede_storica.str.split("/", n=1).str[-1].map(canonical)
    key = ["istat2026", "comune_link"]
    records = records.loc[~records.duplicated(key, keep=False)]
    return frame.merge(records[key + ["persone_collegate", "quota_coorti_pre1993"]], on=key, how="left", validate="one_to_one")


def join_ballots(camera, local):
    areas = pd.read_csv(REPO / "Ricerca/2026-12-03_cluster/comuni.csv", dtype={"istat": str})
    columns = ["Meratese", "Brianza centrale allargata", "Vimercatese"]
    local["circ"] = local.PROVINCIA.map(CIRC)
    local["comune_link"] = local.COMUNE.map(canonical)
    by_place = local.merge(camera, on=["circ", "comune_link"], how="left", validate="many_to_one")
    assert by_place.circ.notna().all()
    by_place = attach_cohorts(by_place)
    by_place = by_place.join(areas.set_index("istat")[columns], on="istat2026", validate="many_to_one")
    by_place["differenza_elettori"] = by_place.comunali_elettori - by_place.camera_elettori
    by_place["differenza_elettori_rilevante"] = by_place.differenza_elettori.abs().gt(by_place.camera_elettori.mul(.025).clip(lower=5))
    by_place["differenza_votanti"] = by_place.comunali_votanti - by_place.camera_votanti
    univocal = by_place.camera_n_nomi.eq(1) | (by_place.COMUNE.eq("MILANO") & by_place.camera_n_nomi.eq(11))
    by_place["corrispondenza"] = (
        by_place.camera_conti_coerenti.eq(True) & univocal
        & by_place.comunali_mancanti.eq(0) & by_place.conflitto_elettori.eq(0) & by_place.conflitto_votanti.eq(0)
        & by_place.comunali_validi.gt(0) & by_place.comunali_validi.le(by_place.comunali_votanti)
    )
    by_place["camera_saldo_pp"] = 100 * (by_place.camera_voti_ulivo - by_place.camera_voti_cdl) / by_place.camera_validi
    by_place["camera_ulivo_pct"] = 100 * by_place.camera_voti_ulivo / by_place.camera_validi
    by_place["camera_cdl_pct"] = 100 * by_place.camera_voti_cdl / by_place.camera_validi
    by_place["comunali_quota_primo_pct"] = 100 * by_place.comunali_voti_primo / by_place.comunali_validi
    by_place["comunali_margine_primo_pp"] = 100 * (by_place.comunali_voti_primo - by_place.comunali_voti_secondo) / by_place.comunali_validi
    for name in ["csx", "cdx", "altre", "indeterminati"]:
        by_place[f"comunali_{name}_pct"] = 100 * by_place[f"comunali_voti_{name}"] / by_place.comunali_validi
    by_place["comunali_saldo_osservato_pp"] = by_place.comunali_csx_pct - by_place.comunali_cdx_pct
    by_place["comunali_saldo_min_pp"] = by_place.comunali_saldo_osservato_pp - by_place.comunali_indeterminati_pct
    by_place["comunali_saldo_max_pp"] = by_place.comunali_saldo_osservato_pp + by_place.comunali_indeterminati_pct
    return by_place


def summaries(table):
    data = table[table.corrispondenza].copy()
    data["eletto_schieramento"] = data.comunali_eletto_primo_turno.eq(1) & data.comunali_classe_primo.isin([SX, DX])
    data["inversione"] = data.eletto_schieramento & ((data.camera_saldo_pp.lt(0) & data.comunali_classe_primo.eq(SX))
                                                      | (data.camera_saldo_pp.gt(0) & data.comunali_classe_primo.eq(DX)))
    data["inversione_sx"] = data.inversione & data.comunali_classe_primo.eq(SX)
    data["inversione_dx"] = data.inversione & data.comunali_classe_primo.eq(DX)
    data["entrambe_coalizioni"] = data.comunali_csx_pct.gt(0) & data.comunali_cdx_pct.gt(0)
    sets = {"Dieci province": data, "Senza capoluoghi": data[~data.COMUNE.isin(CIRC)],
            "Meratese": data[data.Meratese], "Vimercatese": data[data.Vimercatese],
            "Brianza centrale allargata": data[data["Brianza centrale allargata"] & ~data.Meratese]}
    for province, part in data.groupby("PROVINCIA"):
        sets[province] = part
    rows = []
    for name, part in sets.items():
        cohort = part.dropna(subset=["quota_coorti_pre1993"])
        rows.append(dict(territorio=name, corrispondenze=len(part), vittoria_primo_turno_riconoscibile=part.eletto_schieramento.sum(),
                         inversioni_sx_comune_cdl_camera=part.inversione_sx.sum(), inversioni_dx_comune_ulivo_camera=part.inversione_dx.sum(),
                         entrambe_coalizioni=part.entrambe_coalizioni.sum(), n_camera_ulivo=part.camera_saldo_pp.gt(0).sum(),
                         n_camera_cdl=part.camera_saldo_pp.lt(0).sum(), copertura_coorti=len(cohort),
                         quota_coorti_pre1993_pct=100 * cohort.quota_coorti_pre1993.mean(),
                         n_continuita_sindaco=part.comunali_sindaco_confermato.notna().sum(),
                         sindaco_confermato_pct=100 * part.comunali_sindaco_confermato.mean()))
    return data, pd.DataFrame(rows)


def comparable_towns(data):
    base = pd.read_csv(REPO / "Ricerca/2026-12-03_meccanismi/risultati/base-comunale.csv", dtype={"istat2026": str})
    social = ["log_pop_1991", "autonomi", "impiegati", "manif_residenti", "pendolari_milano_1991"]
    vote = ["dc_media_1972_1987", "lega_storica_1992", "pds_prc_1992", "si_aborto_1981_mpv"]
    fields = ["istat2026", "raccordo_un_ente", "pop_censimento_1991"] + social + vote
    primary = data.merge(base[fields], on="istat2026", how="inner", validate="many_to_one")
    pool = primary.loc[primary.raccordo_un_ente.eq(1)].dropna(subset=social + vote)
    chosen = pool[pool.Meratese | pool.COMUNE.eq("VIMERCATE")]
    donors = pool[~(pool.Meratese | pool.Vimercatese | pool["Brianza centrale allargata"])]
    rows = []
    for label, features in [("Struttura sociale 1991", social), ("Struttura e storia elettorale", social + vote)]:
        scale = donors[features].std(ddof=0)
        for target in chosen.itertuples():
            pop = target.pop_censimento_1991
            same_scale = donors.pop_censimento_1991.gt(15000).eq(pop > 15000)
            candidates = donors[donors.pop_censimento_1991.between(pop / 2, pop * 2) & same_scale].copy()
            origin = pd.Series({name: getattr(target, name) for name in features})
            difference = (candidates[features] - origin) / scale
            candidates["distanza_rms"] = difference.pow(2).mean(axis=1).pow(.5)
            candidates["scarto_standardizzato_massimo"] = difference.abs().max(axis=1)
            closest = candidates.nsmallest(5, "distanza_rms")
            for rank, match in enumerate(closest.itertuples(), 1):
                rows.append(dict(specifica=label, riferimento=target.COMUNE, istat_riferimento=target.istat2026,
                                 confronto=match.COMUNE, provincia=match.PROVINCIA, istat_confronto=match.istat2026,
                                 n_donatori_popolazione=len(candidates), rango=rank, distanza_rms=match.distanza_rms,
                                 scarto_standardizzato_massimo=match.scarto_standardizzato_massimo,
                                 camera_saldo_pp=match.camera_saldo_pp, comunali_classe_primo=match.comunali_classe_primo,
                                 esito_blocco_osservato=match.eletto_schieramento, inversione_sx=match.inversione_sx,
                                 inversione_dx=match.inversione_dx))
    return pd.DataFrame(rows)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("camera", type=Path, help="Archivio ministeriale camera-20010513.zip")
    args = parser.parse_args()
    table = join_ballots(parliament(args.camera), mayoral())
    outcomes, grouped = summaries(table)
    audit = table[KEY + ["circ", "camera_comune", "camera_collegi", "camera_n_collegi", "camera_n_nomi", "camera_conti_coerenti",
         "differenza_elettori", "differenza_elettori_rilevante", "differenza_votanti", "camera_elettori", "comunali_elettori", "comunali_mancanti", "comunali_non_collegati",
                         "conflitto_elettori", "conflitto_votanti", "corrispondenza"]]
    audit.to_csv(HERE / "raccordo-storico.csv", index=False)
    outcomes.drop(columns="comune_link").sort_values(["PROVINCIA", "COMUNE"]).to_csv(HERE / "risultati-stesso-giorno.csv", index=False, float_format="%.6f")
    grouped.to_csv(HERE / "confronti-territoriali.csv", index=False, float_format="%.6f")
    comparable_towns(outcomes).to_csv(HERE / "comuni-comparabili.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    main()
