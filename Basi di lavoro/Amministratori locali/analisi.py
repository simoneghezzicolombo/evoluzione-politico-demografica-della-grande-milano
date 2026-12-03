import json
from itertools import product

import numpy as np
import pandas as pd

from base import ROOT, OUT, BASE, TOWNS, YEARS, REFORM, read_csv, resolve_party, town_key

ROLES = {"sindaco": 0, "assessore": 1, "consigliere": 2, "altro": 3}
AREAS = json.loads((ROOT / "perimetri.json").read_text(encoding="utf-8"))
GROUPS = {label: set(TOWNS.loc[TOWNS.nome_norm.isin({town_key(x) for x in towns}), "istat2026"])
          for label, towns in AREAS.items()}
GROUPS["Dieci province"] = set(TOWNS.istat2026)
GROUPS["Dieci province senza le tre aree"] = GROUPS["Dieci province"] - set.union(
    *(GROUPS[n] for n in ("Meratese", "Brianza centrale allargata", "Vimercatese")))

POLITICAL_FAMILY = {
    "PCI": "PCI/PDS/DS", "PCI/PDS": "PCI/PDS/DS", "PDS": "PCI/PDS/DS", "DS": "PCI/PDS/DS",
    "MSI": "MSI/AN", "AN": "MSI/AN", "DC": "area ex DC", "PPI": "area ex DC",
    "CCD": "area ex DC", "CENTRO CRISTIANO DEMOCRATICO": "area ex DC", "CDU": "area ex DC",
    "UDC": "area ex DC",
}


def save(frame, name):
    frame.to_csv(OUT / (name + ".csv"), index=False)


def primary(frame, keys):
    return frame.sort_values(["priorita_ruolo", "data_elezione", "riga_fonte"],
                             ascending=[True, False, True]).drop_duplicates(keys)


def memberships(frame, code):
    return pd.concat([frame[frame[code].isin(towns)].assign(area=label)
                      for label, towns in GROUPS.items()], ignore_index=True)


def transitions(local, nationwide):
    before = local[local.anno.le(1992) & local.ruolo.ne("altro")]
    baseline_year = before.groupby(["id_persona", "luogo"]).anno.transform("max")
    origins = primary(before[before.anno.eq(baseline_year)], ["id_persona", "luogo"])
    origins = origins[["id_persona", "luogo", "istat2026", "anno", "ruolo", "partito",
                       "PARTITO_LISTA_COALIZIONE"]].rename(columns={
                           "luogo": "luogo_origine", "istat2026": "comune_origine",
                           "anno": "anno_origine", "ruolo": "ruolo_origine",
                           "partito": "partito_origine", "PARTITO_LISTA_COALIZIONE": "etichetta_origine"})
    outcomes = nationwide[nationwide.data_elezione.ge(REFORM) & nationwide.anno.ge(1993) &
                          nationwide.ruolo.ne("altro")].copy()
    # Use the first eligible observation through 2005, with a five-year follow-up afterwards.
    early = outcomes[outcomes.anno.le(2005)]
    first_year = early.groupby("id_persona").anno.transform("min")
    first = primary(early[early.anno.eq(first_year)], ["id_persona"])
    keep = ["id_persona", "anno", "luogo", "ruolo", "partito", "PARTITO_LISTA_COALIZIONE", "data_elezione"]
    dest = first[keep].rename(columns={s: f"{s}_destinazione" for s in keep if s != "id_persona"})
    pairs = origins.merge(dest, on="id_persona", how="left", validate="m:1")
    last_year = nationwide.groupby("id_persona").anno.max()
    pairs["ultima_carica_osservata"] = pairs.id_persona.map(last_year)
    pairs["altra_sede"] = pairs.luogo_destinazione.ne(pairs.luogo_origine).where(pairs.anno_destinazione.notna())
    pairs["altro_ruolo"] = pairs.ruolo_destinazione.ne(pairs.ruolo_origine).where(pairs.anno_destinazione.notna())
    start_party = pairs.partito_origine
    end_party = pairs.partito_destinazione
    start_family = start_party.map(POLITICAL_FAMILY).fillna(start_party)
    end_family = end_party.map(POLITICAL_FAMILY).fillna(end_party)
    unclassified = r"mancante|generico|indipendente|multipla|non classificata"
    pairs["esito"] = np.select(
        [end_party.isna(), end_party.eq("civica senza orientamento"),
         start_party.str.contains(unclassified, na=True) | end_party.str.contains(unclassified, na=True),
         start_party.eq(end_party), start_family.eq(end_family)],
        ["nessuna nuova carica osservata entro 2005", "civica senza orientamento",
         "orientamento incerto", "stessa etichetta", "famiglia con continuità documentabile"],
        default="altra etichetta classificata")
    save(pairs, "transizioni-individuali")
    all_pairs = memberships(pairs, "comune_origine")
    all_pairs["partito_destinazione"] = all_pairs.partito_destinazione.fillna("nessuna nuova carica osservata entro 2005")
    for group_keys, name in (
        (["area", "partito_origine", "partito_destinazione"], "matrice-transizioni"),
        (["area", "ruolo_origine", "partito_origine", "partito_destinazione"], "matrice-transizioni-per-carica"),
        (["area", "esito"], "esiti-di-transizione"),
    ):
        counts = all_pairs.groupby(group_keys, as_index=False).size().rename(columns={"size": "n"})
        save(counts, name)
    return pairs


def flows(nationwide, local):
    years = nationwide[["id_persona", "anno"]].drop_duplicates().sort_values(["id_persona", "anno"])
    years["precedente"] = years.groupby("id_persona").anno.shift()
    years["rientro"] = years.precedente.notna() & years.anno.sub(years.precedente).gt(1)
    first = years.groupby("id_persona").anno.min()
    years["prima_osservazione"] = years.id_persona.map(first).eq(years.anno)
    years["dopo_1993"] = years.id_persona.map(first).ge(1993)
    years["prima_finestra"] = pd.cut(years.anno, bins=[1985, 1986, 1989, 1992, 1995, 2000, 2005, 2010],
        labels=["1986 (censura)", "1987–1989", "1990–1992", "1993–1995", "1996–2000", "2001–2005", "2006–2010"])
    person_year = primary(nationwide, ["id_persona", "anno"]).merge(
        years, on=["id_persona", "anno"], validate="1:1")
    roles = nationwide.groupby(["id_persona", "anno"], as_index=False).agg(
        n_sedi=("luogo", "nunique"), n_ruoli=("ruolo", "nunique"), n_etichette=("partito", "nunique"))
    person_year = person_year.merge(roles, on=["id_persona", "anno"], validate="1:1")
    person_year[["id_persona", "anno", "prima_osservazione", "rientro", "ambito",
                 "istat2026", "luogo", "ruolo", "partito", "eta", "donna", "laurea",
                 "nato_in_comune", "n_sedi", "n_ruoli", "n_etichette",
                 "PARTITO_LISTA_COALIZIONE", "TITOLO_DI_STUDIO", "PROFESSIONE", "SEDE_NASCITA"]].to_parquet(
        OUT / "persona-anno.parquet", index=False)
    person = person_year.groupby("id_persona", as_index=False).agg(
        prima_osservazione=("anno", "min"), ultima_osservazione=("anno", "max"),
        anni_osservati=("anno", "nunique"), rientri=("rientro", "sum"))
    person = person.merge(nationwide.groupby("id_persona", as_index=False).agg(
        comuni_osservati=("luogo", "nunique")),
        on="id_persona", validate="1:1")
    person["anni_nell_area"] = person.id_persona.map(nationwide[nationwide.ambito].groupby("id_persona").anno.nunique())
    save(person, "persone")
    # Use one observation per person and historical municipality on first observation.
    entries = local.merge(years, on=["id_persona", "anno"], validate="m:1")
    entries = entries[entries.prima_osservazione].copy()
    entries["eta"] = (entries.data_nomina - entries.data_nascita).dt.days.div(365.2425).where(
        entries.data_nomina.dt.year.eq(entries.anno)).fillna(entries.eta)
    first_by_mun = memberships(entries, "istat2026")
    summaries = first_by_mun.groupby(["area", "prima_finestra"], observed=True, as_index=False).agg(
        n=("id_persona", "size"), eta_media=("eta", "mean"), n_eta=("eta", "count"), donne=("donna", "mean"),
        n_genere=("donna", "count"), laureati=("laurea", "mean"), n_titolo=("laurea", "count"),
        nati_in_comune=("nato_in_comune", "mean"), n_nascita=("nato_in_comune", "count"))
    save(summaries, "profili-prime-osservazioni")
    for field in ("PROFESSIONE", "SEDE_NASCITA", "partito", "ruolo", "TITOLO_DI_STUDIO"):
        summary = first_by_mun.groupby(["area", "prima_finestra", field], observed=True, as_index=False).size()
        save(summary, "prime-osservazioni-" + field.lower().replace("_", "-"))
    return entries, person_year


def panel_commune(local, all_local, person_year):
    attrs = person_year[["id_persona", "anno", "prima_osservazione", "rientro", "dopo_1993"]]
    local = local.merge(attrs, on=["id_persona", "anno"], validate="m:1")
    summaries = local.groupby(["istat2026", "anno"], as_index=False).agg(
        persone_collegate=("id_persona", "nunique"), prime_osservazioni=("prima_osservazione", "sum"),
        rientri=("rientro", "sum"), quota_coorti_dal_1993=("dopo_1993", "mean"),
        eta_media=("eta", "mean"), quota_donne=("donna", "mean"), quota_laureati=("laurea", "mean"))
    counts = all_local.groupby(["istat2026", "anno"], as_index=False).agg(
        righe=("riga_fonte", "count"), enti_storici=("sede_storica", "nunique"))
    universe = pd.DataFrame(product(TOWNS.istat2026, YEARS), columns=["istat2026", "anno"])
    series = universe.merge(counts, on=["istat2026", "anno"], how="left", validate="1:1").merge(
        summaries, on=["istat2026", "anno"], how="left", validate="1:1")
    series["coperto"] = series.righe.notna()
    series["quota_prime_osservazioni"] = series.prime_osservazioni.div(series.persone_collegate)
    save(series, "comune-anno")

    observed = local[local.data_elezione.notna()].copy()
    frame = observed.groupby(["istat2026", "sede_storica", "data_elezione"]).anno.transform("min")
    first = observed[observed.anno.eq(frame)].copy()
    first["civica_anonima"] = first.partito.eq("civica senza orientamento")
    first["presente_prima_della_riforma"] = ~first.dopo_1993
    first["noto_gia_prima_elezione"] = ~first.prima_osservazione
    elections = first.groupby(["istat2026", "sede_storica", "data_elezione"], as_index=False).agg(
        primo_anno_osservato=("anno", "min"), persone_collegate=("id_persona", "nunique"),
        popolazione_legale=("pop_legale", "max"), quota_coorti_pre1993=("presente_prima_della_riforma", "mean"),
        quota_gia_osservati=("noto_gia_prima_elezione", "mean"), quota_civiche_anonime=("civica_anonima", "mean"),
        eta_media=("eta", "mean"), quota_donne=("donna", "mean"), quota_laureati=("laurea", "mean"))
    elections["dopo_legge_81"] = elections.data_elezione.ge(REFORM)
    elections["dimensione"] = pd.cut(elections.popolazione_legale, [0, 2999, 15000, np.inf],
                                    labels=["fino a 2999", "3000–15000", "oltre 15000"])
    save(elections, "comune-elezione-anagrafe")
    post = elections[elections.dopo_legge_81].sort_values("data_elezione").drop_duplicates("sede_storica")
    post = post[post.data_elezione.dt.year.le(1998)].copy()
    post["fascia_rinnovo"] = np.where(post.data_elezione.dt.year.le(1994), "1993–1994", "1995–1998")
    info = memberships(post, "istat2026")
    groups = info.groupby(["area", "fascia_rinnovo", "dimensione"], observed=True, as_index=False).agg(
        comuni_storici=("sede_storica", "nunique"), quota_coorti_pre1993=("quota_coorti_pre1993", "mean"),
        quota_gia_osservati=("quota_gia_osservati", "mean"), quota_civiche_anonime=("quota_civiche_anonime", "mean"),
        eta_media=("eta_media", "mean"), quota_donne=("quota_donne", "mean"), quota_laureati=("quota_laureati", "mean"))
    save(groups, "primo-rinnovo-per-dimensione")
    return post


def main():
    raw = pd.read_parquet(OUT / "cariche-annuali.parquet")
    raw["priorita_ruolo"] = raw.ruolo.map(ROLES)
    usable = raw[raw.id_persona.notna() & raw.ruolo.ne("altro")].copy()
    local = primary(usable[usable.ambito], ["id_persona", "anno", "luogo", "sede_storica"])
    pairs = transitions(local, usable)
    _, people = flows(usable, local)
    post = panel_commune(local, raw[raw.ambito], people)
    vocab = raw[raw.ambito].groupby(["PARTITO_LISTA_COALIZIONE", "partito"], as_index=False).agg(
        righe=("anno", "size"), prima=("anno", "min"), ultima=("anno", "max"))
    save(vocab, "dizionario-etichette")
    print("Righe totali", len(raw), "ambito", int(raw.ambito.sum()), "persone", people.id_persona.nunique(),
          "transizioni", len(pairs), "primi rinnovi", len(post))


if __name__ == "__main__":
    main()
