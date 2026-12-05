"""Extend the audited election timeline with explicitly matched survey scores."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
RESEARCH = REPO / "Ricerca"
ATLAS = REPO / "Basi di lavoro/Mosaico10PV"
BASE = "Dieci province"
AXES = {"lrgen": "CHES generale", "lrecon": "CHES economia",
        "galtan": "CHES valori", "eu_position": "CHES integrazione europea"}
SOURCES = {
    "ches": ("https://github.com/chesdata/chesdata.github.io/releases/download/ches-trend/1999-2024_CHES_dataset_meansV2.csv",
             "254384ab9f542bbaa62ec7e0dc36f2d0cc0471629c2c9587d0ecaed34914a033"),
    "ray": ("https://github.com/chesdata/chesdata.github.io/releases/download/ches-europe/1984-1999_dataset_means.csv",
            "a548b60fdd60c6bed971f7efcb677bc58bc9d55372ced1417a0acb666a94a30e"),
}

parser = ArgumentParser()
for name in SOURCES:
    parser.add_argument(f"--{name}", type=Path)
args = parser.parse_args()

def read_release(name):
    url, digest = SOURCES[name]
    source = getattr(args, name)
    raw = source.read_bytes() if source else urlopen(url, timeout=30).read()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"Versione inattesa del file {name}")
    return pd.read_csv(BytesIO(raw))

ches = read_release("ches").query("country == 8").set_index(["year", "party_id"])
ray = read_release("ray").query("it == 1").set_index(["year", "party_id"])
votes = pd.read_csv(ATLAS / "voti-di-lista-1946-2024.csv", sep=";", dtype={"Codice Istat": str})
groups = pd.read_csv(RESEARCH / "2026-12-03_cluster/comuni.csv", dtype={"istat": str})
areas = {BASE: groups.istat}
for name in ("Meratese", "Brianza centrale allargata", "Vimercatese"):
    areas[name] = groups.loc[groups[name], "istat"]
for name in ("Merate", "Olgiate Molgora", "Vimercate", "Milano", "Monza", "Seregno", "Busto Arsizio"):
    areas[name] = groups.loc[groups.Comune.eq(name), "istat"]

# Direct party matches. An explicitly different CHES wave can be used after the slash.
DIRECT = {
    "camera_2001": (2002, {"Forza Italia": 815, "Democratici Sinistra": 802, "Lega Nord": 811,
                            "Alleanza Nazionale": 805, "Rifondazione Comunista": 803, "Lista di Pietro": 828,
                            "Pannella-Bonino": (1999, 820), "Comunisti Italiani": (1999, 836),
                            "Partito Pensionati": (2006, 830), "Fiamma Tricolore": (1999, 821),
                            "Nuovo Psi": (2006, 835), "Svp": (1999, 827)}),
    "europee_2004": (2006, {"FORZA ITALIA": 815, "LEGA NORD": 811, "ALLEANZA NAZIONALE": 805,
                            "RIFONDAZIONE COMUNISTA": 803, "UNIONE DI CENTRO": 814,
                            "FED.DEI VERDI": 808, "PARTITO PENSIONATI": 830, "COMUNISTI ITALIANI": 836,
                            "A.P. UDEUR": 829, "FIAMMA TRICOLORE": (1999, 821)}),
    "camera_2008": (2010, {"Il Popolo della Liberta'": 815, "Partito Democratico": 837,
                            "Lega Nord": 811, "Di Pietro Italia dei Valori": 828, "Unione di Centro": 814,
                            "Partito Socialista": 839, "Svp": 827}),
    "europee_2009": (2010, {"IL POPOLO DELLA LIBERTA'": 815, "PARTITO DEMOCRATICO": 837,
                            "LEGA NORD": 811, "DI PIETRO ITALIA DEI VALORI": 828,
                            "UNIONE DI CENTRO": 814, "SINISTRA E LIBERTA'": 838}),
    "camera_2013": (2014, {"Partito Democratico": 837, "Il Popolo della Liberta'": (2010, 815),
                            "Movimento 5 Stelle Beppegrillo.It": 845, "Lega Nord": 811,
                            "Scelta Civica Con Monti Per l'Italia": 846, "Sinistra Ecologia Liberta'": 838,
                            "Fratelli d'Italia": 844, "Unione di Centro": 814, "Centro Democratico": 843, "Svp": 827}),
    "camera_2018": (2019, {"Lega": 811, "Movimento 5 Stelle": 845, "Partito Democratico": 837,
                            "Forza Italia": 815, "Fratelli d'Italia Con Giorgia Meloni": 844}),
    "camera_2022": (2024, {"Fratelli d'Italia Con Giorgia Meloni": 844, "Lega Per Salvini Premier": 811,
                            "Forza Italia": 815, "Movimento 5 Stelle": 845, "+Europa": 832}),
}

PROXIES = {
    "camera_2001": {
        "La Margherita": ([(2002, 823), (2002, 819), (2002, 825), (2002, 829)], "Media PPI, Democratici, RI e UDEUR"),
        "Ccd-Cdu": ([(2002, 814), (2002, 818)], "Media CCD e CDU"),
        "Il Girasole": ([(1999, 808), (2006, 807)], "Media Verdi e SDI"),
    },
    "europee_2004": {
        "UNITI NELL'ULIVO": ([(2006, 802), (2006, 819), (2006, 807), (2006, 832)], "Media DS, Margherita, SDI e MRE"),
        "LISTA EMMA BONINO": ([(2006, 813)], "Radicali come proxy"),
        "DIPIETRO OCCHETTO": ([(2006, 828)], "IdV come proxy"),
    },
    "camera_2008": {
        "La Sinistra l'Arcobaleno": ([(2010, 803), (2010, 836), (2010, 808), (2010, 842)], "Media PRC, PdCI, Verdi, Sinistra Democratica"),
    },
    "europee_2009": {
        "LISTA MARCO PANNELLA - EMMA BONINO": ([(2006, 813)], "Radicali come proxy"),
        "RIFOND.COM. - SIN.EUROPEA - COM.ITALIANI": ([(2010, 803), (2010, 836)], "Media PRC e PdCI"),
    },
    "camera_2013": {
        "Rivoluzione Civile": ([(2014, 803), (2010, 836), (2010, 808), (2010, 828)], "Media PRC, PdCI, Verdi e IdV"),
    },
    "camera_2018": {
        "+Europa": ([(2019, 813)], "Radicali come proxy"),
        "Liberi e Uguali": ([(2019, 838)], "Sinistra Italiana come proxy"),
        "Svp - Patt": ([(2019, 827)], "SVP come proxy"),
    },
    "camera_2022": {
        "Partito Democratico - Italia Democratica e Progressista": ([(2024, 837)], "PD come proxy"),
        "Azione - Italia Viva - Calenda": ([(2024, 849)], "Azione come proxy"),
        "Alleanza Verdi e Sinistra": ([(2024, 850), (2024, 838)], "Media Europa Verde e Sinistra Italiana"),
    },
}

rows = []
ledger = []
correlations = []
atlas = json.loads((REPO / "src/dati.json").read_text(encoding="utf-8"))
towns = [x[0] for x in atlas["towns"]]
prior = pd.read_csv(RESEARCH / "2026-12-04_scarti-relativi/scarti-dalle-dieci-province.csv")
prior["fonte"] = "Ricostruzione già verificata"
prior["copertura_voti_10p_pct"] = np.nan
old_ches = pd.read_csv(RESEARCH / "2026-12-04_ches/profili-ches-territori.csv").query("territorio == @BASE").set_index("elezione")
for axis, label in AXES.items():
    is_axis = prior.indicatore.eq(label)
    prior.loc[is_axis, "copertura_voti_10p_pct"] = prior.loc[is_axis, "consultazione"].map(old_ches[f"copertura_{axis}_pct"])
old_historic = pd.read_csv(RESEARCH / "2026-12-04_prima-repubblica/profili-sondaggi-territori.csv").query("territorio == @BASE").set_index("elezione")
is_historic = prior.indicatore.str.startswith(("Barnes", "Ray"))
prior.loc[is_historic, "copertura_voti_10p_pct"] = prior.loc[is_historic, "consultazione"].map(old_historic.copertura_pct)

def describe(election, name, local, scores, unit, direction, source, pct):
    local = local.dropna()
    spread = local.std(ddof=0)
    assert spread > 0
    for area, value in scores.items():
        native_gap = value - scores[BASE]
        rows.append(dict(consultazione=election, indicatore=name, territorio=area,
                         valore=value, riferimento_10p=scores[BASE], scarto_nativo=native_gap,
                         unita_nativa=unit, deviazione_standard_comuni=spread,
                         scarto_standardizzato=direction * native_gap / spread,
                         comuni_riferimento=len(local), comuni_territorio=local.index.isin(areas[area]).sum(),
                         fonte=source, copertura_voti_10p_pct=pct))

def aggregate(election, label, base, factor, unit, source, share=None):
    v = base.set_index("Codice Istat")
    v = v[v.denominatore.gt(0)]
    local = v.numeratore / v.denominatore
    scores = {}
    for area, members in areas.items():
        t = v.loc[v.index.intersection(members)]
        if len(t):
            scores[area] = t.numeratore.sum() / t.denominatore.sum()
    describe(election, label, local, scores, unit, factor, source, share)

def score_lists(election, matches, axes, source):
    v = votes.loc[votes.elezione.eq(election)]
    x = v.merge(matches, on="lista", how="left", validate="many_to_one")
    assert set(matches.lista).issubset(v.lista)
    total = x.voti.sum()
    for axis, (label, direction, unit) in axes.items():
        scored = x[x[axis].notna()].copy()
        scored["numeratore"] = scored.voti * scored[axis]
        counts = scored.groupby("Codice Istat")[["voti", "numeratore"]].sum().rename(
            columns={"voti": "denominatore"}).reset_index()
        aggregate(election, label, counts, direction, unit, source, 100*scored.voti.sum()/total)
        if axis == "lrgen":
            c = counts.set_index("Codice Istat")
            atlas_scores = pd.Series({towns[int(key)]: value for key, value in atlas["orientation"][election]["towns"].items()})
            pairs = pd.concat([-c.numeratore / c.denominatore, atlas_scores], axis=1).dropna()
            correlations.append(dict(consultazione=election, fonte=source, comuni=len(pairs),
                                     rho_spearman=pairs.rank().corr().iloc[0, 1]))
    master = x.groupby("lista").voti.sum().rename("voti_10p").reset_index().merge(
        matches, on="lista", how="left", validate="one_to_one")
    ledger.append(master.assign(consultazione=election, fonte=source, quota_validi_10p=100*master.voti_10p/total))

spec = {axis: (name, 1 if axis == "eu_position" else -1, "1–7" if axis == "eu_position" else "0–10")
        for axis, name in AXES.items()}
for election, (wave, names) in DIRECT.items():
    entries = [(label, [key if isinstance(key, tuple) else (wave, key)], "Raccordo di partito")
               for label, key in names.items()]
    entries.extend((label, keys, note) for label, (keys, note) in PROXIES[election].items())
    positions = []
    for label, keys, note in entries:
        s = ches.loc[keys, list(AXES)]
        assert s.notna().all().all()
        positions.append(dict(lista=label, raccordo=note,
                              rilevazioni_id=" + ".join(f"{year}/{pid}" for year, pid in keys),
                              **s.mean().to_dict()))
    score_lists(election, pd.DataFrame(positions), spec, "CHES, ondata di un altro anno")

# An early expert measure specifically on European integration.
ray89 = {"DC": [801], "PCI": [802], "PSI": [804], "MSI-DN": [805], "DEM.PROL": [816],
         "PLI-PRI-FED": [810,806], "PSDI": [807], "FED.LISTE VERDI": [808],
         "LEGA LOMBARDA-A.NORD": [811], "L.ANTIPROIB.DROGA": [813]}
score_lists("europee_1989", pd.DataFrame([
    dict(lista=label, posizione=ray.loc[[(1988, pid) for pid in ids], "position"].mean(),
         rilevazioni_id=" + ".join(f"1988/{pid}" for pid in ids),
         raccordo=({"PLI-PRI-FED": "Media PLI e PRI", "L.ANTIPROIB.DROGA": "Radicali come proxy"}.get(label, "Raccordo di partito")))
    for label, ids in ray89.items()
]), {"posizione": ("Ray integrazione europea", 1, "1–7")}, "Ray, riferimento 1988")

# A reported five-category ordinal classification from the CNEP 1996 contextual report.
cnep = {"Pds": 2, "Rifondazione Comunista": 2, "Federazione dei Verdi": 1,
        "Rinnovamento It-Dini": 1, "Pop-Svp-Pri-Ud-Prodi": 1, "Lega Nord": 0,
        "Ccd-Cdu": -1, "Forza Italia": -1, "Alleanza Nazionale": -2}
score_lists("camera_1996", pd.DataFrame([
    dict(lista=label, posizione=value, raccordo="PPI come proxy della lista comune" if label.startswith("Pop") else "Categoria CNEP")
    for label, value in cnep.items()
]), {"posizione": ("CNEP sinistra–destra ordinale", 1, "−2–+2")}, "CNEP 1996")

ref = pd.read_csv(RESEARCH / "2026-12-03_meccanismi/risultati/referendum-verificati.csv",
                  dtype={"istat2026": str}).rename(columns={"istat2026": "Codice Istat"})
historic_ref = {"DIVORZIO": (-1, "No all’abrogazione del divorzio"),
                "Interruzione gravidanza (Proposta Movimento per la vita)": (-1, "No al quesito restrittivo sull’aborto"),
                "Interruzione gravidanza (Proposta radicale)": (1, "Sì al quesito radicale sull’aborto")}
other_ref_suffixes = {"Finanziamento pubblico dei partiti": "finanziamento", "Ordine pubblico": "ordine_pubblico",
                      "Ergastolo": "ergastolo", "Porto d'armi": "porto_armi", "Indennita' di contingenza": "scala_mobile"}
for (date, question), v in ref.groupby(["data", "QUESITO"]):
    sign, label = historic_ref.get(question, (1, f"Sì · {question}"))
    v = v.assign(denominatore=v.NUMVOTISI + v.NUMVOTINO,
                 numeratore=100 * (v.NUMVOTISI if sign == 1 else v.NUMVOTINO))
    suffix = "_mpv" if "restrittivo" in label else "_radicali" if "radicale" in label else ""
    if question in other_ref_suffixes:
        suffix = "_" + other_ref_suffixes[question]
    aggregate(f"referendum_{date[:4]}{suffix}", label, v, 1, "pp", "Referendum verificati")

series = pd.concat([prior, pd.DataFrame(rows)], ignore_index=True).sort_values(["consultazione", "indicatore", "territorio"])
assert not series.duplicated(["consultazione", "indicatore", "territorio"]).any()
assert series.query("territorio == @BASE").scarto_standardizzato.eq(0).all()
assert series[series.indicatore.eq("Saldo atlante")].consultazione.nunique() == 30
assert series[series.indicatore.eq("CHES generale")].consultazione.nunique() == 12
series.to_csv(HERE / "serie-completa-1946-2026.csv", index=False, float_format="%.8f")
pd.concat(ledger, ignore_index=True).to_csv(HERE / "raccordi-aggiuntivi.csv", index=False, float_format="%.8f")

old_corr = pd.read_csv(RESEARCH / "2026-12-04_ches-confronti/confronto-correlazioni-comuni.csv")
old_corr = old_corr.query("riscontro == 'saldo_atlante' and misura == 'lrgen'").copy()
old_corr["rho_spearman"] *= -1
old_corr["fonte"] = "CHES dello stesso anno di riferimento"
old_corr = old_corr.rename(columns={"elezione": "consultazione"})
comparison = pd.concat([old_corr[["consultazione", "fonte", "comuni", "rho_spearman"]], pd.DataFrame(correlations)])
assert comparison.consultazione.nunique() == len(comparison) == 12
comparison.sort_values("consultazione").to_csv(HERE / "accordo-ches-atlante.csv", index=False, float_format="%.8f")
