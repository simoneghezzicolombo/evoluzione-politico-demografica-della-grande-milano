"""ITANES transitions, municipal bounds and a simulation of ecological regression."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pyreadstat


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
ORIGINS = ["DC", "PDS e RC", "Lega", "PSI", "Altre liste", "Non voto", "Non aveva l’età", "Non dichiarato"]
DESTINATIONS = ["PPI", "Forza Italia", "Lega", "AN", "PDS e RC", "Altre liste",
                "Coalizione o risposta generica", "Astensione", "Bianca o nulla", "Non dichiarato"]
REPS = 3000
BASE_PPI = .24


def load_survey(archive):
    with TemporaryDirectory() as tmp, ZipFile(archive) as source:
        path = Path(tmp) / '1994.sav'
        path.write_bytes(source.read("1994/ITA1994_(itvers2005).sav"))
        raw, _ = pyreadstat.read_sav(path, user_missing=True, usecols=["q14", "q27", "q34", "reg", "zgg", "weight"])
    assert len(raw) == 2600 and raw.weight.gt(0).all()
    raw["origin"] = raw.q34.map({
        1: "DC", 2: "Lega", 5: "PDS e RC", 14: "PDS e RC", 11: "PSI", 17: "Non voto", 18: "Non aveva l’età",
    })
    raw["origin"] = raw.origin.fillna(raw.q34.between(1, 16).map({True: "Altre liste", False: "Non dichiarato"}))
    list_codes = {
        18: "AN", 45: "AN", 21: "Forza Italia", 42: "Forza Italia", 22: "Lega", 23: "Lega", 24: "Lega", 44: "Lega",
        28: "PPI", 46: "PPI", 30: "PDS e RC", 33: "PDS e RC", 34: "PDS e RC", 35: "PDS e RC",
        43: "PDS e RC", 48: "PDS e RC",
    }
    generic = {*range(1, 9), 15, 16, 27, 29, 52}
    raw["dest"] = raw.q27.map(list_codes).fillna("Altre liste")
    raw.loc[raw.q27.isin(generic), "dest"] = "Coalizione o risposta generica"
    raw.loc[~raw.q27.between(1, 52), "dest"] = "Non dichiarato"
    raw.loc[raw.q27.eq(55), "dest"] = "Bianca o nulla"
    raw.loc[raw.q14.eq(1), "dest"] = "Astensione"
    return raw


def survey_tables(raw):
    matrix = raw.groupby(["origin", "dest"]).weight.agg(n="size", peso="sum")
    matrix = matrix.reindex(pd.MultiIndex.from_product([ORIGINS, DESTINATIONS], names=["origin", "dest"]), fill_value=0)
    matrix["quota_totale"] = 100 * matrix.peso / matrix.peso.sum()
    matrix["quota_origine"] = 100 * matrix.peso / matrix.groupby(level="origin").peso.transform("sum")
    matrix.to_csv(HERE / "matrice-itanes.csv", float_format="%.8f")

    areas = {"Italia": raw, "Nord-Ovest": raw[raw.zgg.eq(1)], "Lombardia": raw[raw.reg.eq("LOM")]}
    results = []
    for area, data in areas.items():
        dc = data[data.origin.eq("DC")]
        weights = dc.weight
        neff = weights.sum() ** 2 / weights.pow(2).sum()
        z = 1.959964
        for dest in DESTINATIONS:
            mask = dc.dest.eq(dest)
            rate = weights[mask].sum() / weights.sum()
            mid = (rate + z * z / (2 * neff)) / (1 + z * z / neff)
            half = z * np.sqrt((rate * (1 - rate) + z * z / (4 * neff)) / neff) / (1 + z * z / neff)
            results.append({
                "area": area, "dest": dest, "n_dc": len(dc), "n_dest": int(mask.sum()), "n_eff": neff,
                "quota": 100 * rate, "quota_non_ponderata": 100 * mask.mean(),
                "limite_inf_indicativo": 100 * max(0, mid - half), "limite_sup_indicativo": 100 * min(1, mid + half),
            })
    pd.DataFrame(results).to_csv(HERE / "ex-dc-per-area.csv", index=False, float_format="%.6f")


def municipal_counts():
    repo = RESEARCH.parent
    voters = pd.read_csv(RESEARCH / "2026-12-03_meccanismi/risultati/affluenza-verifica.csv", dtype={"istat2026": str})
    ballots = pd.read_csv(repo / "Basi di lavoro/Mosaico10PV/voti-di-lista-1946-2024.csv", sep=";",
                          dtype={"Codice Istat": str}).rename(columns={"Codice Istat": "istat"})
    membership = pd.read_csv(RESEARCH / "2026-12-03_cluster/comuni.csv", dtype={"istat": str}).set_index("istat")
    periods = [(1992, "Dc", "dc"), (1994, "P.POPOLARE ITALIANO", "ppi")]
    mattarellum = pd.read_csv(RESEARCH / "2026-12-05_mattarellum/due-schede-comuni.csv", dtype={"istat": str})
    checked_1994 = mattarellum.loc[mattarellum.anno.eq(1994)].set_index("istat").elettori.rename("elettori_1994")
    panels = []
    for year, label, name in periods:
        census = voters.loc[voters.anno.eq(year) & voters.geografia_controllata.eq(True),
                            ["istat2026", "elettori"]].set_index("istat2026")
        census = census.rename(columns={"elettori": f"elettori_{year}"})
        if year == 1994:
            census = census.elettori_1994.combine_first(checked_1994).to_frame()
        rows = ballots.loc[ballots.elezione.eq(f"camera_{year}") & ballots.lista.eq(label)]
        counts = rows.groupby("istat").voti.sum().rename(name)
        panels.append(census.join(counts).fillna({name: 0}))
    panel = pd.concat(panels, axis=1, join="inner").join(membership, how="inner")
    panel = panel[["elettori_1992", "elettori_1994", "dc", "ppi", "Meratese", "Brianza centrale allargata"]].copy()
    assert (panel.dc <= panel.elettori_1992).all() and (panel.ppi <= panel.elettori_1994).all()
    return panel


def calculate_bounds(panel):
    meratese = panel.Meratese
    centrale = panel["Brianza centrale allargata"] & ~meratese
    areas = {"Meratese": panel[meratese], "Brianza centrale": panel[centrale], "Dieci province": panel}
    rows = []
    for area, members in areas.items():
        minimum_common_pool = np.maximum(members.elettori_1992, members.elettori_1994)
        for churn in [0, .05, .10]:
            union = minimum_common_pool + np.ceil(churn * np.minimum(members.elettori_1992, members.elettori_1994))
            minimum = np.maximum(0, members.dc + members.ppi - union).sum()
            maximum = np.minimum(members.dc, members.ppi).sum()
            total = members.dc.sum()
            rows.append({"area": area, "comuni": len(members), "ricambio_addizionale_pct": 100 * churn,
                         "dc_1992": int(total), "ppi_1994": int(members.ppi.sum()),
                         "admissible_min_pct": 100 * minimum / total, "admissible_max_pct": 100 * maximum / total})
    pd.DataFrame(rows).to_csv(HERE / "limiti-comunali.csv", index=False, float_format="%.6f")
    return {k: v for k, v in areas.items() if k != "Dieci province"}


def fit_ecological(counts, n, x):
    """Linear ecological regression, HC3 variance of the probability at x = 1."""
    design = np.column_stack([np.ones(len(x)), x])
    inv = np.linalg.pinv(design)
    y = counts / n
    coef = y @ inv.T
    fitted = coef @ design.T
    leverage = (design * inv.T).sum(axis=1)
    contrast = np.array([1., 1.]) @ inv
    variance = np.square((y - fitted) * contrast / (1 - leverage)).sum(axis=1)
    return coef.sum(axis=1), variance


def synthetic_area(rng, panel, gap, correlation):
    # Keep real counts of DC voters and eligible voters in 1992 as the baseline.
    n = panel.elettori_1992.to_numpy(dtype=int)
    dc = panel.dc.to_numpy(dtype=int)
    x = dc / n
    profile = (x - x.mean()) / x.std()
    noise = rng.normal(0, .010, size=(REPS, len(n)))
    p_other = np.clip(.055 + correlation * profile + noise, .005, .25)
    count = rng.binomial(dc, BASE_PPI + gap, size=(REPS, len(n)))
    count += rng.binomial(n - dc, p_other)
    return fit_ecological(count, n, x)


def simulate(areas):
    rng = np.random.default_rng(921994)
    rows = []
    scenarios = [("Probabilità indipendente dalla quota DC", 0.),
                 ("PPI tra gli altri in crescita con la quota DC nel Meratese", .008),
                 ("PPI tra gli altri in calo con la quota DC nel Meratese", -.008)]
    for name, correlation in scenarios:
        for gap in [0., .025, .05, .075, .10, .125, .15, .175, .20]:
            mer, mer_var = synthetic_area(rng, areas["Meratese"], gap, correlation)
            ctrl, ctrl_var = synthetic_area(rng, areas["Brianza centrale"], 0., 0.)
            estimate = mer - ctrl
            half = 1.959964 * np.sqrt(mer_var + ctrl_var)
            excludes_zero = (estimate - half > 0) | (estimate + half < 0)
            rows.append({
                "scenario": name, "repliche": REPS, "delta_reale_pp": 100 * gap,
                "delta_stimato_medio_pp": 100 * estimate.mean(), "bias_pp": 100 * (estimate - gap).mean(),
                "rmse_pp": 100 * np.sqrt(np.square(estimate - gap).mean()),
                "copertura_pct": 100 * (np.abs(estimate - gap) <= half).mean(),
                "rilevamento_due_code_pct": 100 * excludes_zero.mean(),
                "rilevamento_direzione_positiva_pct": 100 * (estimate - half > 0).mean(),
            })
    pd.DataFrame(rows).to_csv(HERE / "monte-carlo.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("itanes", type=Path)
    inputs = cli.parse_args()
    survey_tables(load_survey(inputs.itanes))
    simulate(calculate_bounds(municipal_counts()))
