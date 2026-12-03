from collections import Counter

import numpy as np
import pandas as pd

from base import ROOT, OUT, REFORM, TOWNS, norm
from analisi import memberships, primary, ROLES, save


def election_links(raw, longitudinal):
    polls = pd.read_csv(OUT / "candidati-sindaco.csv", dtype={"istat2026": str}, parse_dates=["data"])
    winners = polls[polls.ELETTO.fillna("").str.strip().eq("S")].copy()
    winners["nominativo"] = (winners.COGNOME.fillna("") + " " + winners.NOME.fillna("")).map(norm)
    mayors = raw[raw.ruolo.eq("sindaco") & raw.ambito].copy()
    mayors["nominativo"] = (mayors.COGNOME + " " + mayors.NOME).map(norm)
    dates = mayors[["istat2026", "data_elezione", "nominativo"]].drop_duplicates()
    winners = winners.reset_index(drop=True).reset_index(names="riga")
    joined = winners.merge(dates, on=["istat2026", "nominativo"], how="left")
    joined["giorni"] = joined.data.sub(joined.data_elezione).dt.days.abs()
    closest = joined.sort_values("giorni").drop_duplicates("riga")
    closest["esatto"] = closest.giorni.eq(0)
    closest["entro_un_giorno"] = closest.giorni.le(1)
    coverage = closest.groupby(closest.data.dt.year.rename("anno")).agg(
        candidati_eletti=("riga", "size"), esatti=("esatto", "sum"),
        entro_un_giorno=("entro_un_giorno", "sum"))
    coverage.to_csv(OUT / "verifica-eletti-anagrafe.csv")
    city = ["Merate", "Olgiate Molgora", "Vimercate", "Seregno"]
    codes = set(TOWNS.loc[TOWNS.comune2026.isin(city), "istat2026"])
    for code in codes:
        subset = longitudinal[longitudinal.istat2026.eq(code)].copy()
        subset["dc_esplicita"] = subset.partito.eq("DC")
        dates = subset.groupby("data_elezione").anno.transform("min")
        subset = subset[subset.anno.eq(dates)]
        group = subset.groupby(["data_elezione", "anno"], as_index=False).agg(
            persone=("id_persona", "nunique"), in_carica_nel_1992=("in_carica_nel_1992", "sum"),
            visti_entro_1992=("visti_entro_1992", "sum"), dc_esplicita=("dc_esplicita", "sum"))
        group["comune"] = TOWNS.set_index("istat2026").loc[code, "comune2026"]
        yield group


def longitudinal_checks():
    raw = pd.read_parquet(OUT / "cariche-annuali.parquet")
    raw["priorita_ruolo"] = raw.ruolo.map(ROLES)
    active = raw[raw.id_persona.notna() & raw.ruolo.ne("altro")].copy()
    local = primary(active[active.ambito], ["id_persona", "anno", "sede_storica"])
    anchor = set(local.loc[local.anno.eq(1992), "id_persona"])
    previous = set(active.loc[active.anno.le(1992), "id_persona"])
    local["in_carica_nel_1992"] = local.id_persona.isin(anchor)
    local["visti_entro_1992"] = local.id_persona.isin(previous)
    save(pd.concat(election_links(raw, local)), "rinnovi-quattro-comuni")

    times = active[["id_persona", "anno", "luogo"]].drop_duplicates().sort_values(["id_persona", "luogo", "anno"])
    times["precedente"] = times.groupby(["id_persona", "luogo"]).anno.shift()
    times["nuovo_intervallo"] = times.precedente.isna() | times.anno.sub(times.precedente).gt(1)
    times["intervallo"] = times.groupby(["id_persona", "luogo"]).nuovo_intervallo.cumsum()
    spells = times.groupby(["id_persona", "luogo", "intervallo"], as_index=False).anno.agg(
        inizio_osservato="min", fine_osservata="max", anni="size")
    save(spells, "intervalli-osservati-per-sede")

    may_shift = active[["id_persona", "anno", "luogo"]].drop_duplicates()
    outside = active.groupby("id_persona").ambito.min().eq(False)
    link_check = pd.DataFrame([{
        "righe_area": int(raw.ambito.sum()),
        "righe_escluse_link": int((raw.ambito & raw.id_persona.isna()).sum()),
        "persone_con_piu_sedi": int(may_shift.groupby("id_persona").luogo.nunique().gt(1).sum()),
        "persone_con_sede_esterna": int(outside.sum()),
        "persone_con_rientro_stessa_sede": spells.loc[spells.intervallo.gt(1), "id_persona"].nunique(),
    }])
    save(link_check, "verifica-linkage")

    pre = local[local.anno.eq(1992)].drop_duplicates(["id_persona", "istat2026"])
    linked_local = pre.merge(local[local.anno.gt(1992)][["id_persona", "istat2026", "anno"]],
                             on=["id_persona", "istat2026"], suffixes=("", "_post"))
    in_post = active[active.anno.gt(1992)].groupby("id_persona").anno.min()
    pos_local = linked_local.groupby(["id_persona", "istat2026"]).anno_post.min()
    pre = pre.assign(prima_dopo_1992=pre.id_persona.map(in_post),
                     prima_nello_stesso_comune=pre.set_index(["id_persona", "istat2026"]).index.map(pos_local))
    matched_election = active[active.data_elezione.ge(REFORM)].groupby("id_persona").anno.min()
    pre["primo_rinnovo_osservato"] = pre.id_persona.map(matched_election)
    pre["ricompare_qualsiasi_dal_1993"] = pre.prima_dopo_1992.notna()
    pre["ricompare_stesso_comune_dal_1993"] = pre.prima_nello_stesso_comune.notna()
    pre["ricompare_dopo_rinnovo_entro_2005"] = pre.primo_rinnovo_osservato.le(2005)
    late = active[active.data_elezione.ge("1995-01-01") & active.anno.le(2005)]
    anchor_late = late.groupby("id_persona").anno.transform("min")
    late = primary(late[late.anno.eq(anchor_late)], ["id_persona"])[["id_persona", "partito"]]
    pre["dopo_1995"] = pre.id_persona.map(late.set_index("id_persona").partito).fillna("nessuna")
    areas = memberships(pre, "istat2026")
    groups = areas.groupby(["area", "partito"], as_index=False).agg(
        n=("id_persona", "size"), qualsiasi_1993_2010=("ricompare_qualsiasi_dal_1993", "sum"),
        stesso_comune_1993_2010=("ricompare_stesso_comune_dal_1993", "sum"),
        dopo_rinnovo_entro_2005=("ricompare_dopo_rinnovo_entro_2005", "sum"))
    save(groups, "tenuta-coorte-1992")
    save(areas.groupby(["area", "partito", "dopo_1995"], as_index=False).size(),
         "matrice-robustezza-1992-rinnovi-dal-1995")
    print(link_check.to_string(index=False))


if __name__ == "__main__":
    longitudinal_checks()
