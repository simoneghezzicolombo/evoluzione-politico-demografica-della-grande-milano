"""Compare three parliamentary ballots and hold both constituency boundaries fixed."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CAMERA = HERE.parent / "2026-12-05_mattarellum"
ADMIN = REPO / "Basi di lavoro/Amministratori locali"
sys.path.insert(0, str(ADMIN))
from base import town_key  # noqa: E402

YEARS = {1994: "19940327", 1996: "19960421", 2001: "20010513"}
SENATE_SHA = {
    1994: "12447455906c22aebf8ab813885c303b31459d069666cd83d05f8fb28284d183",
    1996: "6a94a7abf865b1537142622fa6769922435cb92e7e58effeaa46214bf38a2f82",
    2001: "a0732405b816942b2fd67db5957ab7d57fb39f7dd363aba44a8f15fabeafc741",
}
SENATE_CODES = {
    1994: {"sx": ["PROGRESSISTI"], "dx": ["POLO DELLE LIBERTA'", "ALLEANZA NAZIONALE"], "centro": ["PATTO PER L'ITALIA"]},
    1996: {"sx": ["L'ULIVO", "PROGRESSISTI (1996)"], "dx": ["POLO PER LE LIBERTA'"], "lega": ["LEGA NORD"]},
    2001: {"sx": ["L'ULIVO"], "dx": ["CASA DELLE LIBERTA'"], "rc": ["RIFONDAZIONE COMUNISTA"]},
}
AREAS = ["Meratese", "Vimercatese", "Brianza centrale allargata", "Brianza centrale (9)"]
TOWNS = ["Olgiate Molgora", "Vimercate", "Merate", "Montevecchia", "Monza", "Milano", "Seregno", "Busto Arsizio"]
NATIONAL_BALLOTS = ["p", "u", "s"]
SCORE = ["saldo_p", "saldo_u", "saldo_s", "saldo_s_con_rc", "saldo_u_due_blocchi", "saldo_s_due_blocchi",
         "saldo_u_con_lega", "saldo_s_con_lega", "saldo_s_con_pannella_milano5", "s_meno_u", "s_meno_p", "u_meno_p"]


def numbers(series):
    return pd.to_numeric(series.str.strip().str.replace(",", ".", regex=False), errors="coerce")


def aliases_and_areas():
    route = pd.read_csv(ADMIN / "elaborati/raccordo-territoriale.csv", dtype={"istat2026": str}).dropna(subset=["istat2026"])
    areas = pd.read_csv(REPO / "Ricerca/2026-12-03_cluster/comuni.csv", dtype={"istat": str}).set_index("istat")
    former = route[["DESCRIZIONE_COMUNE", "istat2026"]].set_axis(["nome", "istat"], axis=1)
    current = areas.Comune.rename_axis("istat").reset_index().rename(columns={"Comune": "nome"})
    aliases = pd.concat([former, current], ignore_index=True)
    aliases["nome"] = aliases.nome.map(town_key)
    aliases["regione"] = np.where(aliases.istat.str.startswith("003"), "PIEMONTE", "LOMBARDIA")
    aliases = aliases.drop_duplicates()
    aliases = aliases[~aliases.duplicated(["nome", "regione"], keep=False)]
    return aliases, areas


def historize(frame, aliases, year):
    raw = frame.COMUNE.str.strip().str.upper()
    milan = raw.str.fullmatch(r"MILANO\s*([0-9]+|[IVX]+)|PARTE DI COMUNE MILANO") & frame.regione.eq("LOMBARDIA")
    frame["nome"] = raw.mask(milan, "MILANO").map(town_key)
    matched = frame.merge(aliases, on=["nome", "regione"], how="inner", validate="many_to_one")
    if year == 1994:
        short = frame[frame.regione.eq("LOMBARDIA") & frame.nome.eq("MONTICELLO")]
        if not short.empty:
            assert matched[matched.nome.eq("MONTICELLO")].empty
            matched = pd.concat([matched, short.assign(istat="097054")], ignore_index=True)
    return matched


def senate(path, year, aliases):
    if sha256(path.read_bytes()).hexdigest() != SENATE_SHA[year]:
        raise ValueError(f"Archivio del Senato diverso dalla versione verificata: {path.name}")
    with ZipFile(path) as source:
        town = pd.read_csv(source.open(f"senato-{YEARS[year]}.txt"), sep=";", encoding="cp1252", dtype=str, keep_default_na=False)
        candidate = pd.read_csv(source.open(f"Senato_{year}_candlista.txt"), sep=";", encoding="cp1252", dtype=str, keep_default_na=False)
    key = ["REGIONE", "COLLEGIO", "LISTA"]
    town = town[town.REGIONE.isin(["LOMBARDIA", "PIEMONTE"])].copy()
    town[key] = town[key].apply(lambda column: column.str.strip())
    candidate = candidate.rename(columns={"descrlista": "LISTA"})
    candidate[key] = candidate[key].apply(lambda column: column.str.strip())
    town["voti"] = numbers(town.VOTI_LISTA)
    town["s_elettori"] = numbers(town.ELETTORI)
    town["s_votanti"] = numbers(town.VOTANTI)
    town["s_bianche"] = numbers(town.SCHEDE_BIANCHE)
    assert not town.duplicated(key + ["COMUNE"]).any()
    audited = town.groupby(key).voti.sum().rename("somma_comuni").to_frame().join(
        candidate.assign(voti=lambda a: numbers(a.votiLista))
        .groupby(key).voti.sum().rename("totale_candidati"), how="left"
    )
    audited["scarto_archivi"] = audited.somma_comuni - audited.totale_candidati
    code = SENATE_CODES[year]
    for family in ["sx", "dx", "lega", "rc", "centro"]:
        town[f"s_{family}"] = town.voti.where(town.LISTA.isin(code.get(family, [])), 0)
    alternative = town.COLLEGIO.eq("Milano 5") & town.LISTA.eq("PANNELLA-SGARBI") & (year == 1996)
    town["s_alternativa_polo"] = town.voti.where(alternative, 0)
    slots = town.groupby(["REGIONE", "COLLEGIO", "COMUNE"], as_index=False).agg(
        s_validi=("voti", "sum"), s_sx=("s_sx", "sum"), s_dx=("s_dx", "sum"),
        s_lega=("s_lega", "sum"), s_rc=("s_rc", "sum"), s_centro=("s_centro", "sum"),
        s_alternativa_polo=("s_alternativa_polo", "sum"),
        s_elettori=("s_elettori", "first"), s_votanti=("s_votanti", "first"), s_bianche=("s_bianche", "first"),
        n_registri=("s_elettori", "nunique"), n_votanti=("s_votanti", "nunique"), n_bianche=("s_bianche", "nunique"),
        schede_aventi_lista=("voti", "count"), offerte=("voti", "size"),
    )
    slots["s_coerente"] = (slots.n_registri.eq(1) & slots.n_votanti.eq(1) & slots.n_bianche.eq(1)
                            & slots.schede_aventi_lista.eq(slots.offerte) & slots.s_validi.gt(0)
                            & (slots.s_validi + slots.s_bianche).le(slots.s_votanti) & slots.s_votanti.le(slots.s_elettori))
    slots["s_collegio"] = slots.REGIONE + " / " + slots.COLLEGIO.str.upper()
    slots = historize(slots.rename(columns={"REGIONE": "regione"}), aliases, year)
    return slots.assign(anno=year), audited.reset_index().assign(anno=year)


def camera_seats(folder, aliases):
    manifest = pd.read_csv(HERE.parent / "2026-12-03_meccanismi/fonti-elezioni.csv").set_index("file")
    frames = []
    for year, date in YEARS.items():
        path = folder / f"camera-{date}.zip"
        if sha256(path.read_bytes()).hexdigest() != manifest.at[path.name, "sha256_o_errore"]:
            raise ValueError(f"Archivio Camera diverso dalla versione verificata: {path.name}")
        with ZipFile(path) as source:
            towns = pd.read_csv(source.open(f"Camera_{date}_Uninom_Scrutini.txt"), sep=";", encoding="cp1252", dtype=str)
        names = towns[towns.circ.isin(["LOMBARDIA 1", "LOMBARDIA 2", "LOMBARDIA 3", "PIEMONTE 2"])].copy()
        names["regione"] = names.circ.str.split().str[0]
        names["u_collegio"] = names.circ + " / " + names.coll.str.upper()
        named = historize(names.rename(columns={"comune": "COMUNE"}), aliases, year)
        frames.append(named[["istat", "u_collegio"]].drop_duplicates().assign(anno=year))
    return pd.concat(frames, ignore_index=True)


def aggregate_panel(senate_slots, house, districts):
    votes = ["s_validi", "s_sx", "s_dx", "s_lega", "s_rc", "s_centro", "s_elettori", "s_votanti", "s_alternativa_polo"]
    audit = senate_slots.groupby(["istat", "anno"]).agg(s_coerente=("s_coerente", "all"),
                                                          collegi_senato=("s_collegio", "nunique"),
                                                          s_collegio=("s_collegio", "first"))
    senators = senate_slots.groupby(["istat", "anno"])[votes].sum(min_count=1).join(audit)
    house = house.merge(districts.groupby(["istat", "anno"]).agg(u_collegio=("u_collegio", "first"),
                                                                collegi_camera=("u_collegio", "size")),
                        on=["istat", "anno"], validate="one_to_one")
    covered = house.merge(senators, on=["istat", "anno"], how="left", validate="one_to_one")
    covered["s_raccordabile"] = covered.s_coerente.eq(True) & covered.s_elettori.le(covered.elettori)
    covered["rapporto_elettori"] = covered.s_elettori / covered.elettori
    usable = covered[covered.s_raccordabile].groupby("istat").anno.nunique()
    covered["campione_comune"] = covered.istat.isin(usable[usable.eq(3)].index)
    result = covered[covered.campione_comune].copy()
    result["p_sx"] = result.p_sinistra
    result["p_dx"] = result.p_polo + result.p_an_autonoma
    result["u_sx"] = result.u_sinistra
    result["u_dx"] = result.u_polo + result.u_an_autonoma
    result["u_lega"] = result.u_lega_autonoma
    return covered, result


def metrics(counts):
    scores = pd.DataFrame(index=counts.index)
    for ballot in NATIONAL_BALLOTS:
        left, right, valid = [counts[f"{ballot}_{part}"] for part in ["sx", "dx", "validi"]]
        scores[f"quota_sx_{ballot}"] = 100 * left / valid
        scores[f"quota_dx_{ballot}"] = 100 * right / valid
        scores[f"saldo_{ballot}"] = 100 * (left - right) / valid
        scores[f"saldo_{ballot}_due_blocchi"] = 100 * (left - right) / (left + right)
        if ballot in ["u", "s"]:
            scores[f"saldo_{ballot}_con_lega"] = scores[f"saldo_{ballot}"] - 100 * counts[f"{ballot}_lega"] / valid
    scores["saldo_s_con_rc"] = scores.saldo_s + 100 * counts.s_rc / counts.s_validi
    scores["saldo_s_con_pannella_milano5"] = scores.saldo_s - 100 * counts.s_alternativa_polo / counts.s_validi
    scores["s_meno_u"] = scores.saldo_s - scores.saldo_u
    scores["s_meno_p"] = scores.saldo_s - scores.saldo_p
    scores["u_meno_p"] = scores.saldo_u - scores.saldo_p
    return scores


def territorial_scores(data, areas, numbers):
    territories = {"Dieci province": areas.index, "Dieci province senza Milano": areas.index[areas.Comune.ne("Milano")]}
    territories.update({name: areas.index[areas[name]] for name in AREAS})
    territories.update({name: areas.index[areas.Comune.eq(name)] for name in TOWNS})
    rows = []
    for label, places in territories.items():
        subset = data[data.istat.isin(places)].groupby("anno")
        counts = subset[numbers].sum()
        rows.append(counts.join(metrics(counts)).assign(territorio=label, comuni=subset.size()))
    return pd.concat(rows).reset_index().set_index(["territorio", "anno"])


def compared(groups):
    rows = []
    for place in groups.index.get_level_values("territorio").unique():
        for ref in ["Dieci province", "Brianza centrale allargata", "Dieci province senza Milano"]:
            values = groups.loc[place, SCORE] - groups.loc[ref, SCORE]
            rows.append(values.assign(territorio=place, riferimento=ref))
    return pd.concat(rows).reset_index()


def crossed_districts(data, areas, numbers):
    stable = data[data.collegi_camera.eq(1) & data.collegi_senato.eq(1)]
    focus = {name: areas.index[areas.Comune.eq(name)] for name in TOWNS[:4]}
    focus["Meratese"] = areas.index[areas.Meratese]
    rows = []
    for (year, lower, upper), frame in stable.groupby(["anno", "u_collegio", "s_collegio"]):
        for place, codes in focus.items():
            mask = frame.istat.isin(codes)
            if not mask.any() or mask.all():
                continue
            counts = {"territorio": frame.loc[mask, numbers].sum(), "riferimento": frame.loc[~mask, numbers].sum()}
            scores = metrics(pd.DataFrame(counts).T)
            differences = scores.loc["territorio", SCORE] - scores.loc["riferimento", SCORE]
            rows.append(differences.to_dict() | dict(anno=year, territorio=place, collegio_camera=lower,
                                                       collegio_senato=upper, n_territorio=mask.sum(), n_riferimento=(~mask).sum()))
    return pd.DataFrame(rows)


def sensitivity(data, areas, fields):
    plausible = data.rapporto_elettori.between(.75, .97).groupby(data.istat).all()
    strict = data[data.istat.isin(plausible.index[plausible])]
    regions = compared(territorial_scores(strict, areas, fields)).assign(campione="Rapporto elettori 0,75–0,97 in tutte le tornate")
    return regions


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("senato", type=Path, help="Cartella con gli ZIP ufficiali del Senato")
    parser.add_argument("camera", type=Path, help="Cartella con gli ZIP ufficiali della Camera")
    args = parser.parse_args()
    aliases, areas = aliases_and_areas()
    incoming = [senate(args.senato / f"senato-{date}.zip", year, aliases) for year, date in YEARS.items()]
    senate_slots, checks = (pd.concat(part, ignore_index=True) for part in zip(*incoming, strict=True))
    house = pd.read_csv(CAMERA / "due-schede-comuni.csv", dtype={"istat": str})
    coverage, data = aggregate_panel(senate_slots, house, camera_seats(args.camera, aliases))
    fields = [f"{b}_{family}" for b in NATIONAL_BALLOTS for family in ["sx", "dx", "validi"]]
    fields += ["u_lega", "s_lega", "s_rc", "s_centro", "elettori", "s_elettori", "s_votanti", "s_alternativa_polo"]
    groups = territorial_scores(data, areas, fields)
    info = ["istat", "anno", "Comune", "Provincia", "u_collegio", "s_collegio", "collegi_camera", "collegi_senato"]
    for filename, frame in {
        "camera-senato-comuni.csv": data[info + fields + ["rapporto_elettori"]].join(metrics(data)),
        "camera-senato-territori.csv": groups.reset_index(),
        "scarti-territoriali.csv": compared(groups),
        "stessi-candidati-camera-e-senato.csv": crossed_districts(data, areas, fields),
        "raccordo-comunale.csv": coverage[info + ["s_coerente", "elettori", "s_elettori", "rapporto_elettori", "s_raccordabile", "campione_comune"]],
        "verifica-totali-senato.csv": checks,
        "sensibilita-registri.csv": sensitivity(data, areas, fields),
    }.items():
        frame.to_csv(HERE / filename, index=False, float_format="%.6f")


if __name__ == "__main__":
    main()
