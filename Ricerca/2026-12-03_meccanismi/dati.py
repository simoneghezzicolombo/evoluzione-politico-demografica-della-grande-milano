from collections import defaultdict
import io
import json
from pathlib import Path
import re
import sys
import zipfile

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
ADMIN = REPO / "Basi di lavoro/Amministratori locali"
ATLAS = REPO / "Basi di lavoro/Mosaico10PV"
HISTORY = ROOT.parent / "2026-12-03_traiettorie/Riallineamento storico"
OUT = ROOT / "risultati"
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(ADMIN))
from base import PROV_BY_NAME, norm, town_key, locate

DATES = {1994: "1994-03-27", 1996: "1996-04-21", 2001: "2001-05-13"}
REFORM = pd.Timestamp("1993-03-28")
TARGET = {
    1994: {"popolari": ["P.POPOLARE ITALIANO"], "lega": ["LEGA NORD"], "fi": ["FORZA ITALIA"],
           "destra": ["ALLEANZA NAZIONALE"]},
    1996: {"popolari": ["Pop-Svp-Pri-Ud-Prodi"], "lega": ["Lega Nord"], "fi": ["Forza Italia"],
           "destra": ["Alleanza Nazionale"]},
    2001: {"popolari": ["La Margherita"], "lega": ["Lega Nord"], "fi": ["Forza Italia"],
           "destra": ["Alleanza Nazionale", "Fiamma Tricolore"]},
}


def read(path, code="istat2026", **kwargs):
    return pd.read_csv(path, dtype={code: str}, **kwargs)


def save(frame, name):
    frame.reset_index().to_csv(OUT / (name + ".csv"), index=False)


def ratios(source, cols, result):
    return source[cols].sum(axis=1, min_count=1).div(source[result].where(source[result].gt(0)))


def historical_map():
    route = read(ADMIN / "elaborati/raccordo-territoriale.csv", code="ISTAT_CODICE_COMUNE")
    route["istat2026"] = route.istat2026.map(lambda v: str(int(v)).zfill(6) if pd.notna(v) else pd.NA)
    valid = route.dropna(subset=["istat2026"])
    # Before revisions to provincial boundaries, each historical code has one successor.
    candidates = valid.groupby("ISTAT_CODICE_COMUNE").istat2026.agg(lambda v: tuple(sorted(set(v))))
    return valid, {code: targets[0] for code, targets in candidates.items() if len(targets) == 1}


def counts_from_zip(path):
    with zipfile.ZipFile(path) as archive:
        available = [n for n in archive.namelist() if re.search(r"-\d{8}(?:_Proporzionale)?\.txt$", n, re.I)]
        name, = available
        content = archive.read(name)
    for codec in ("utf-8-sig", "cp1252", "latin1"):
        try:
            decoded = content.decode(codec)
            break
        except UnicodeDecodeError:
            continue
    return decoded


def num(series):
    return pd.to_numeric(series.astype("string").str.strip().str.replace(",", ".", regex=False), errors="coerce")


def elections(towns, historic):
    history = read(ATLAS / "voto-comunale-1946-2024.csv", "Codice Istat", sep=";").rename(
        columns={"Codice Istat": "istat2026"})
    tallies = read(ATLAS / "voti-di-lista-1946-2024.csv", "Codice Istat", sep=";").rename(
        columns={"Codice Istat": "istat2026"})
    tallies["anno"] = tallies.elezione.str[-4:].astype(int)
    camera = tallies[tallies.elezione.str.startswith("camera") |
                    tallies.elezione.eq("assemblea_costituente_1946")].copy()
    camera["label"] = camera.lista.map(norm)
    counts = camera.groupby(["istat2026", "anno", "label"], as_index=False).voti.sum()
    valid = counts.groupby(["istat2026", "anno"]).voti.sum().rename("validi_di_lista")
    locations = defaultdict(set)
    for row in historic.itertuples(index=False):
        locations[town_key(row.DESCRIZIONE_COMUNE)].add(row.istat2026)
    for code, row in towns.iterrows():
        locations[town_key(row.comune)].add(code)
    ballot_parts = []
    audit = []
    for path in sorted((ROOT / "fonti-locali").glob("camera-*.zip")):
        year = int(path.name[7:11])
        d = pd.read_csv(io.StringIO(counts_from_zip(path)), sep=";", dtype=str, keep_default_na=False)
        if "PROVINCIA" in d:
            d = d[d.PROVINCIA.map(norm).isin(PROV_BY_NAME)].copy()
            d["istat2026"] = [locate(PROV_BY_NAME[norm(p)], c)[0] for p, c in zip(d.PROVINCIA, d.COMUNE)]
            field = "PROVINCIA"
        else:
            d = d[d.CIRCOSCRIZIONE.str.startswith(("LOMBARDIA", "PIEMONTE"))].copy()
            code_list = d.COMUNE.map(lambda n: locations[town_key(re.sub(r"^MILANO\s*([0-9]+|[IVX]+)$", "MILANO",
                        n.strip(), flags=re.IGNORECASE))])
            d["istat2026"] = [next(iter(c)) if len(c) == 1 else None for c in code_list]
            # Cabinet geographies span provinces but not macro-region boundaries.
            piemonte = d.CIRCOSCRIZIONE.str.startswith("PIEMONTE")
            d.loc[d.istat2026.notna() & piemonte.ne(d.istat2026.fillna("").str.startswith("003")), "istat2026"] = None
            field = "COLLEGIO"
        for col in ("ELETTORI", "VOTANTI", "VOTI_LISTA"):
            d[col] = num(d[col])
        d = d[d.istat2026.notna()].copy()
        sums = d.groupby("istat2026").VOTI_LISTA.sum(min_count=1).rename("validi_originali")
        electorate = d.groupby(["istat2026", "CIRCOSCRIZIONE", field, "COMUNE"], as_index=False).agg(
            elettori=("ELETTORI", "max"), votanti=("VOTANTI", "max"),
            conflitto=("ELETTORI", lambda x: x.nunique() > 1))
        aggregate = electorate.groupby("istat2026").agg(
            elettori=("elettori", "sum"), votanti=("votanti", "sum"), conflitto=("conflitto", "max"))
        aggregate = aggregate.join(sums).join(valid.xs(year, level="anno"))
        aggregate["geografia_controllata"] = (aggregate.validi_originali.eq(aggregate.validi_di_lista) &
                                              ~aggregate.conflitto & aggregate.elettori.ge(aggregate.votanti) &
                                              aggregate.votanti.ge(aggregate.validi_di_lista))
        aggregate["affluenza"] = (100 * aggregate.votanti / aggregate.elettori).where(aggregate.geografia_controllata)
        aggregate["anno"] = year
        ballot_parts.append(aggregate)
        audit.append((year, len(aggregate), int(aggregate.geografia_controllata.sum())))
    turnout = pd.concat(ballot_parts).reset_index().set_index(["istat2026", "anno"])
    save(turnout, "affluenza-verifica")
    print("Affluenza verificata", audit, flush=True)

    def tally(labels, label):
        return counts[counts.label.isin([norm(l) for l in labels])].groupby(
            ["istat2026", "anno"]).voti.sum().reindex(valid.index, fill_value=0).rename(label)

    prior = {
        "dc": ["Dc"], "pci": ["Pci"], "psi": ["Psi"],
        "psiup": ["Psiup"], "psu_1968": ["Psu"], "socialista_uscita_1948": ["Unita' Socialista"], "psdi": ["Psdi"], "pri": ["Pri"], "pli": ["Pli"],
        "msi": ["Msi", "Msi-Dn"], "lega_storica": ["Lega Lombarda", "Lega Nord"],
        "pds_prc": ["Pds", "Rifondazione Comunista"],
    }
    joined_fronte = counts[counts.label.eq(norm("Fr.Democr.Popolare")) & counts.anno.eq(1948)]
    if not joined_fronte.empty:
        print("Fronte 1948", joined_fronte.label.unique(), flush=True)
    broad = history[history.elezione.str.startswith("camera")].assign(
        anno=lambda x: x.elezione.str[-4:].astype(int)).set_index(["istat2026", "anno"])
    summary = pd.DataFrame(valid)
    for key, values in prior.items():
        summary[key] = 100 * tally(values, key) / valid
    # In 1948 the joint list cannot be allocated separately to PCI and PSI.
    summary.loc[summary.index.get_level_values("anno") == 1948, ["pci", "psi", "psdi"]] = np.nan
    summary.loc[summary.index.get_level_values("anno") == 1968, ["psi", "psdi"]] = np.nan
    summary.loc[summary.index.get_level_values("anno") == 1992, "pci"] = np.nan
    summary.loc[summary.index.get_level_values("anno") == 1946, "psi"] = summary.loc[
        summary.index.get_level_values("anno") == 1946, "psiup"]
    summary["fronte_1948"] = (100 * tally(joined_fronte.label.unique(), "fronte") / valid).where(
        summary.index.get_level_values("anno") == 1948)
    for year, categories in TARGET.items():
        is_year = summary.index.get_level_values("anno") == year
        for outcome, labels in categories.items():
            summary.loc[is_year, outcome] = (100 * tally(labels, outcome) / valid)[is_year]
    summary["sinistre"] = 100 * broad.sinistre.div(broad.validi)
    summary["saldo"] = 100 * (broad.sinistre - broad.destre).div(broad.validi)
    summary["saldo_senza_lega"] = 100 * (broad.sinistre - broad.destre + broad.lega).div(broad.validi)
    summary["saldo_senza_lega_popolari"] = summary.saldo_senza_lega - summary.popolari.where(
        summary.index.get_level_values("anno").isin([1996, 2001]), 0)
    proportions = counts.assign(share=lambda x: x.voti.div(x.set_index(["istat2026", "anno"]).index.map(valid)))
    # Party-label volatility only on the two elections before the PCI split.
    wild = proportions[proportions.anno.isin([1983, 1987])].pivot(
        index=["istat2026", "label"], columns="anno", values="share").fillna(0)
    volatility = wild[1987].sub(wild[1983]).abs().groupby("istat2026").sum() * 50
    summary["affluenza"] = turnout.affluenza
    save(summary.loc[summary.index.get_level_values("anno") <= 2001], "serie-camera")
    return summary, volatility


def referendum():
    previous = read(ADMIN / "elaborati/referendum-storici.csv")
    pieces = [previous[["istat2026", "data", "QUESITO", "NUMVOTISI", "NUMVOTINO", "ELETTORI", "VOTANTI"]]]
    for path in sorted((ROOT / "fonti-locali").glob("referendum-*.zip")):
        content = counts_from_zip(path)
        fields = ["REGIONE", "PROVINCIA", "COMUNE", "NUM_REFERENDUM", "QUESITO", "ELETTORI",
                  "ELETTORI_MASCHI", "VOTANTI", "VOTANTI_MASCHI", "NUMVOTISI", "NUMVOTINO", "SCHEDE_BIANCHE"]
        data = pd.read_csv(io.StringIO(content), sep=";", dtype=str,
                           header=0 if "NUM_REFERENDUM" in content.splitlines()[0] else None, names=fields)
        data = data[data.PROVINCIA.map(norm).isin(PROV_BY_NAME)].copy()
        data["istat2026"] = [locate(PROV_BY_NAME[norm(p)], c)[0] for p, c in zip(data.PROVINCIA, data.COMUNE)]
        data["data"] = pd.to_datetime(path.stem.split("-")[-1]).date().isoformat()
        for col in ("NUMVOTISI", "NUMVOTINO", "ELETTORI", "VOTANTI"):
            data[col] = num(data[col])
        pieces.append(data[[*pieces[0].columns]].dropna(subset=["istat2026"]))
    raw = pd.concat(pieces)
    table = raw.groupby(["istat2026", "data", "QUESITO"])[
        ["NUMVOTISI", "NUMVOTINO", "ELETTORI", "VOTANTI"]].sum(min_count=1)
    table["si"] = 100 * table.NUMVOTISI / (table.NUMVOTISI + table.NUMVOTINO)
    table["affluenza_referendum"] = 100 * table.VOTANTI / table.ELETTORI
    save(table, "referendum-verificati")
    return table


def economy(towns, codes, stable):
    population = read(HISTORY / "censimento_1991_lombardia_piemonte_comuni.csv", "codice_istat_1991")
    population["istat2026"] = population.codice_istat_1991.map(codes)
    population = population[population.istat2026.notna()].groupby("istat2026").sum(numeric_only=True, min_count=1)
    census = pd.DataFrame(index=population.index)
    census["diploma"] = ratios(population, ["P48"], "P46")
    census["laurea"] = ratios(population, ["P47"], "P46")
    census["anziani"] = ratios(population, ["P27", "P28", "P29"], "P1")
    census["proprieta"] = ratios(population, ["A8"], "A2")
    census["autonomi"] = population[["P96", "P97", "P98"]].sum(axis=1).div(
        population[["P96", "P97", "P98", "P101"]].sum(axis=1))
    census["dirigenti"] = population[["P105","P111","P117"]].sum(axis=1).div(population.P61)
    census["impiegati"] = population[["P106","P112","P118"]].sum(axis=1).div(population.P61)
    census["manif_residenti"] = ratios(population, ["P74"], "P63")
    census["amministrazione_residenti"] = ratios(population, ["P80"], "P63")
    census["densita_1991"] = np.log(population.P1.div(towns.km2))
    census["pop_censimento_1991"] = population.P1
    census["raccordo_un_ente"] = stable.reindex(census.index).fillna(False)
    save(census, "structure-sociale-1991")
    with zipfile.ZipFile(ADMIN / "originali/dati-cis_1991.zip") as archive:
        frames = []
        fields = ["codigo","ateco","ul","addetti","ul_istituzioni","addetti_istituzioni"]
        for region in ("01", "03"):
            with archive.open(f"R{region}_CIS_1991.txt") as stream:
                raw = pd.read_fwf(stream, colspecs=[(3,9),(16,19),(26,33),(33,40),(47,54),(54,61)],
                                  dtype=str, names=fields, encoding="cp1252")
            raw["istat2026"] = raw.codigo.map(codes)
            raw = raw.dropna(subset=["istat2026"]).copy()
            for f in fields[2:]:
                raw[f] = num(raw[f])
            raw["div"] = num(raw.ateco.str[:2])
            sum_fields = [*fields[2:]]
            frames.append(raw.groupby(["istat2026","div"])[sum_fields].sum(min_count=1).reset_index())
    by_sector = pd.concat(frames).groupby(["istat2026","div"]).sum(min_count=1)
    save(by_sector, "produzione-comune-divisione-1991")
    overall = by_sector.groupby("istat2026").sum(min_count=1)
    use = by_sector.reset_index()
    mfg = use[use["div"].between(15,37)].groupby("istat2026")[["ul","addetti"]].sum(min_count=1)
    sector = use[use["div"].between(15,37)].pivot(index="istat2026",columns="div",values="addetti").fillna(0)
    shares = sector.div(sector.sum(axis=1),axis=0)
    prod = pd.DataFrame(index=overall.index)
    prod["addetti_ul"] = overall.addetti.div(overall.ul.where(overall.ul.gt(0)))
    prod["addetti_ul_manif"] = mfg.addetti.div(mfg.ul.where(mfg.ul.gt(0)))
    prod["manif_sul_lavoro"] = mfg.addetti.reindex(prod.index).fillna(0).div(overall.addetti.where(overall.addetti.gt(0)))
    prod["occupazione_locale"] = overall.addetti.div(population.P1)
    prod["addetti_istituzioni_residenti"] = overall.addetti_istituzioni.div(population.P1)
    prod["manif_concentrazione"] = shares.pow(2).sum(axis=1, min_count=1)
    for name, divs in {"tessile": [17,18,19], "legno_mobili": [20,36], "meccanica": [27,28,29,30,31,32,33,34,35]}.items():
        prod[f"quota_{name}"] = sector.reindex(columns=divs).fillna(0).sum(axis=1).div(sector.sum(axis=1))
    prod["log_addetti_ul"] = np.log1p(prod.addetti_ul)
    prod["log_addetti_ul_manif"] = np.log1p(prod.addetti_ul_manif)
    save(prod.join(overall.add_prefix("tot_")), "struttura-produttiva-1991")
    return census, prod


def coalition(towns):
    source_path = ADMIN / "elaborati/coalizioni-sindaci-eletti.csv"
    if not source_path.exists():
        source_path = ADMIN / "elaborati/coalizioni-liste-aggregate.csv"
    source = read(source_path, parse_dates=["data"])
    source = source[source.data.ge(REFORM) & source.data.dt.year.le(2001)].copy()
    elections = read(ADMIN / "elaborati/comune-elezione-anagrafe.csv", parse_dates=["data_elezione"])
    elections = elections[elections.data_elezione.ge(REFORM)].sort_values("data_elezione")
    elections["ordine"] = elections.groupby("sede_storica").cumcount() + 1
    elections = elections[elections.ordine.le(2)]
    elections = elections.rename(columns={"data_elezione":"data"})
    by_date = elections.groupby(["istat2026","data"], as_index=False).agg(
        quota_coorti_pre1993=("quota_coorti_pre1993","mean"),
        quota_gia_osservati=("quota_gia_osservati","mean"))
    by_parts = source.sort_values("data").copy()
    by_parts["nome_storico"] = by_parts.COMUNE.map(town_key)
    by_parts["ordine_eligendo"] = by_parts.groupby(["istat2026","nome_storico"]).cumcount() + 1
    labels = by_parts.classificazioni.fillna("").map(lambda x: set(x.split(" | ")))
    by_parts["popolari_nominati"] = labels.map(lambda x: bool(x & {"PPI","Margherita"}))
    by_parts["sinistra_nominata"] = labels.map(lambda x: bool(x & {"PDS","DS","PRC","PdCI","centrosinistra esplicito"}))
    by_parts["destra_nominata"] = labels.map(lambda x: bool(x & {"FI","AN","centrodestra esplicito"}))
    by_parts["lega_nominata"] = labels.map(lambda x: bool(x & {"Lega","Lega e alleati"}))
    by_parts["ppi_e_sinistra"] = by_parts.popolari_nominati & by_parts.sinistra_nominata
    by_parts["ppi_e_destra"] = by_parts.popolari_nominati & by_parts.destra_nominata
    by_parts["orientamento_noto"] = (by_parts.sinistra_nominata | by_parts.destra_nominata |
                                     by_parts.lega_nominata | by_parts.orientamento_verificato.notna())
    by_parts["sinistra_verificabile"] = by_parts.sinistra_nominata | by_parts.orientamento_verificato.eq("centrosinistra")
    by_parts["lega_senza_sinistra"] = by_parts.lega_nominata & ~by_parts.sinistra_verificabile
    by_parts["stato_lista"] = np.select(
        [by_parts.n_liste.isna(), by_parts.orientamento_noto], ["liste non collegate","orientamento documentato"],
        default="liste collegate, orientamento indeterminato")
    result = by_parts.merge(by_date, on=["istat2026","data"], how="left")
    # Keep only candidate's political list labels and aggregate linked shares.
    safe = ["istat2026","PROVINCIA","COMUNE","data","ordine_eligendo","liste_collegate","stato_lista",
            "popolari_nominati","sinistra_verificabile","destra_nominata","lega_senza_sinistra",
            "ppi_e_sinistra","ppi_e_destra","quota_coorti_pre1993","quota_gia_osservati","orientamento_verificato","fonte"]
    save(result.loc[result.ordine_eligendo.le(2),safe].set_index(["istat2026","data"]), "primi-due-rinnovi")
    unique = result[result.istat2026.isin(towns.index) & ~result.duplicated(["istat2026","data"],keep=False)]
    features = {}
    for year, when in DATES.items():
        last = unique.loc[unique.data.lt(when)].sort_values("data").drop_duplicates("istat2026").set_index("istat2026")
        # No information and unknown orientation are separate from an observed political alignment.
        feat = pd.DataFrame(index=towns.index)
        feat["comunali_precedenti"] = feat.index.isin(last.index).astype(float)
        for col in ("sinistra_verificabile","lega_senza_sinistra","ppi_e_sinistra","orientamento_noto"):
            feat[col] = feat.index.map(last[col]).astype(float).fillna(0)
        feat["coorti_pre1993"] = feat.index.map(last.quota_coorti_pre1993)
        feat["coorti_osservate"] = feat.coorti_pre1993.notna().astype(float)
        feat["coorti_pre1993"] = feat.coorti_pre1993.fillna(0)
        feat["data_coalizione_usata"] = feat.index.map(last.data)
        assert feat.data_coalizione_usata.dropna().lt(when).all()
        features[year] = feat.add_suffix(f"_{year}")
    return pd.concat(features.values(),axis=1)


def xy_from_atlas(codes):
    # The atlas already ships simplified geometries in a common projected plane.
    shapes = json.loads((REPO / "src/dati.json").read_text(encoding="utf-8-sig"))["territory"]["shapes"]
    return np.array([shapes[code][-2:] for code in codes], dtype=float)


def main():
    towns = read(ADMIN / "elaborati/comune-analisi-integrata.csv").set_index("istat2026").rename(
        columns={"comune2026":"comune","provincia2026":"provincia","Verso Milano per lavoro (%) 1991":"pendolari_milano_1991"})
    km2 = read(ATLAS / "contesto-comunale.csv", "Codice Istat", sep=";").set_index("Codice Istat")
    towns["km2"] = km2["km²"]
    towns[["x","y"]] = xy_from_atlas(towns.index)
    historic,codes = historical_map()
    stable = historic.assign(nome=historic.DESCRIZIONE_COMUNE.map(town_key)).groupby("istat2026").nome.nunique().eq(1)
    saved, vol = elections(towns,historic)
    pre,post = {},{}
    for t in (1972,1976,1979,1983,1987,1992):
        df = saved.xs(t,level="anno")
        pre[t] = df[["dc","pci","psi","psdi","pri","pli","msi","lega_storica","pds_prc","affluenza"]].add_suffix(f"_{t}")
    for t in DATES:
        post[t] = saved.xs(t,level="anno")[["popolari","lega","fi","destra","sinistre","saldo","saldo_senza_lega",
                                           "saldo_senza_lega_popolari","affluenza","validi_di_lista"]].add_suffix(f"_{t}")
    pre = pd.concat(pre.values(),axis=1)
    pre["dc_media_1972_1987"] = pre[[f"dc_{y}" for y in (1972,1976,1979,1983,1987)]].mean(axis=1)
    pre["dc_erosione_87_92"] = pre.dc_1992 - pre.dc_1987
    pre["volatilita_83_87"] = vol
    pre["laici_1987"] = pre.psdi_1987 + pre.pri_1987 + pre.pli_1987
    ref = referendum()
    extra = {}
    for k, token in (("ref_1978_finanziamento","FINANZIAMENTO"),("ref_1985_scala_mobile","CONTINGENZA")):
        f = ref.reset_index()
        subset = f[f.QUESITO.map(norm).str.contains(token)]
        extra[k] = subset.set_index("istat2026").si
    census, prod = economy(towns,codes,stable)
    keep = ["comune","provincia","x","y","log_pop_1991","crescita_81_91","pendolari_milano_1991",
            "saldo_interno_91_92_per_mille","si_divorzio_1974","si_aborto_1981_mpv","si_aborto_1981_radicale"]
    data = towns[keep].join([pre,pd.concat(post.values(),axis=1),census,prod,coalition(towns),pd.DataFrame(extra)])
    assert data.index.is_unique and len(data)==1243
    save(data,"base-comunale")
    print("Universo",len(data),"1981",data.si_aborto_1981_mpv.count(),"censimento",len(census),"imprese",len(prod),flush=True)


if __name__ == "__main__":
    main()
