"""Publish aggregate cross-sections of practice and recalled votes in EES 1989 and 1994."""
from argparse import ArgumentParser
from pathlib import Path

import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
PRACTICE = {1: "Settimanale", 2: "Settimanale", 3: "Saltuaria", 4: "Rara o mai", 5: "Rara o mai"}
BASE_PRACTICE = ["Rara o mai", "Saltuaria", "Settimanale"]
IDEOLOGY = {**dict.fromkeys(range(1, 5), "Sinistra"), 5: "Centro", 6: "Centro", **dict.fromkeys(range(7, 11), "Destra")}
PARTIES_89 = {1: "PCI", 5: "DC"}
PARTIES_94 = {1: "Forza Italia", 2: "PDS e RC", 3: "PPI", 4: "AN", 5: "PDS e RC",
              6: "Lega Nord", 8: "CCD", 9: "Patto e Segni", 16: "Patto e Segni"}
E89 = "Europee 1989"
C94 = "Camera 1994"
E94 = "Europee 1994"
FIRST = "Prima onda post-europee"
SECOND = "Seconda onda post-europee"
BOTH = "Entrambe le onde post-europee"
DIAGNOSTIC_WAVES = [FIRST, SECOND, BOTH]
AREA_94 = {**dict.fromkeys(range(1, 5), "Nord-ovest"), **dict.fromkeys(range(5, 9), "Nord-est"),
           **dict.fromkeys(range(9, 13), "Centro"), **dict.fromkeys(range(13, 18), "Sud"),
           18: "Isole", 19: "Isole"}
JOBS_94 = {**dict.fromkeys(range(1, 5), "Non occupato"), **dict.fromkeys(range(5, 10), "Autonomo"),
           **dict.fromkeys(range(10, 14), "Impiegato o dirigente"), **dict.fromkeys(range(14, 19), "Servizi o operai")}
SOURCES_89 = "var003 var004 var005 var007 var010 var019 var020 var029 var202 var280 var281 var282".split()
SOURCES_94 = "survey country migrants v2_ita v3 v14 v17_ita v90 v91_ita v111 v112 v113 v114 v345 v346 v347 v361".split()


def load_1989(path):
    raw = pd.read_stata(path, columns=SOURCES_89, convert_categoricals=False)
    raw = raw.query("var003 == 4 and var004 == 3 and var005 == 1").copy()
    assert len(raw) == 957
    dc = raw.var020.eq(5)
    assert dc.sum() > 0 and raw.loc[dc, "var029"].eq(2).all()
    data = pd.DataFrame({"elezione": E89, "onda": FIRST, "peso": raw.var007,
                         "peso_elettorale_1989": raw.var010, "cattolico": raw.var280.eq(1),
                         "pratica": raw.var282.map(PRACTICE), "religioso": raw.var281,
                         "posizione": raw.var202.where(raw.var202.between(1, 10)),
                         "codice_voto": raw.var020, "affluenza": raw.var019})
    party = raw.var020.map(PARTIES_89).fillna("Altre liste")
    return data.assign(partito=party.where((raw.var020.between(1, 18) | raw.var020.eq(60)) & raw.var019.eq(1)))


def load_1994(path):
    raw = pd.read_stata(path, columns=SOURCES_94, convert_categoricals=False)
    raw = raw.query("country == 5 and migrants == 0 and 18 <= v347 <= 100 and survey in [411, 420]").copy()
    assert raw.survey.nunique() == 2 and raw.v3.gt(0).all()
    educ = pd.cut(raw.v345, [0, 14, 18, 60], labels=["Fino a 14", "15–18", "19 e oltre"]).astype(object)
    educ = educ.mask(raw.v345.eq(0), "Studia ancora")
    data = pd.DataFrame({
        "onda": raw.survey.map({411: FIRST, 420: SECOND}), "peso": raw.v3, "cattolico": raw.v111.eq(1),
        "pratica": raw.v112.map(PRACTICE), "religioso": raw.v113,
        "posizione": raw.v114.where(raw.v114.between(1, 10)), "regione": raw.v2_ita,
        "area": raw.v2_ita.map(AREA_94), "eta": pd.cut(raw.v347, [17, 34, 54, 100], labels=["18–34", "35–54", "55 e oltre"]),
        "sesso": raw.v346.map({1: "Uomo", 2: "Donna"}), "istruzione": educ, "lavoro": raw.v361.map(JOBS_94),
    })
    frames = []
    for election, choices, turnout in [(C94, raw.v91_ita, raw.v90), (E94, raw.v17_ita, raw.v14)]:
        valid = choices.between(1, 33) | choices.eq(94)
        assert turnout[valid & raw.survey.eq(411)].eq(1).all()
        party = choices.map(PARTIES_94).fillna("Altre liste").where(valid)
        frames.append(data.assign(elezione=election, codice_voto=choices, partito=party, affluenza=turnout))
    return pd.concat(frames, ignore_index=True)


def profile_rows(data, scope, wave, weight="peso", minimum=35):
    rows = []
    for (election, practice), group in data.groupby(["elezione", "pratica"], observed=True):
        named = group.dropna(subset=["partito"])
        if len(named) < minimum:
            continue
        total = named[weight].sum()
        party_choices = list(dict.fromkeys((PARTIES_89 if election == E89 else PARTIES_94).values())) + ["Altre liste"]
        parts = []
        for party in party_choices:
            picked = named.partito.eq(party)
            share = 100 * named.loc[picked, weight].sum() / total
            parts.append(share)
            rows.append(dict(elezione=election, onda=wave, campione=scope, pesi=weight, pratica=practice,
                             partito=party, n_cattolici=len(group), n_voto_riportato=len(named),
                             risposta_partito_pct=100 * total / group[weight].sum(), quota_pct=share))
        assert np.isclose(sum(parts), 100)
    return rows


def summary_profiles(data89, data94):
    catholic89 = data89.query("cattolico and pratica.notna()")
    catholic94 = data94.query("cattolico and pratica.notna()")
    rows = profile_rows(catholic89, "Italia", FIRST)
    rows += profile_rows(catholic89, "Italia", FIRST, weight="peso_elettorale_1989")
    for wave in DIAGNOSTIC_WAVES:
        scope = catholic94 if wave == BOTH else catholic94[catholic94.onda.eq(wave)]
        rows += profile_rows(scope, "Italia", wave)
        rows += profile_rows(scope[scope.area.isin(["Nord-ovest", "Nord-est"])], "Nord", wave)
        rows += profile_rows(scope[scope.regione.isin([3, 4])], "Lombardia e Milano", wave)
    self_religious = catholic94[catholic94.onda.eq(SECOND) & catholic94.religioso.eq(1)]
    rows += profile_rows(self_religious, "Italia, si definiscono religiosi", SECOND)
    return pd.DataFrame(rows)


def religious_identity(data89, data94):
    old = data89.query("cattolico and pratica.notna()")
    new = data94.query("elezione == @E94 and cattolico and pratica.notna()")
    rows = []
    for (election, wave, practice), group in pd.concat([old, new]).groupby(["elezione", "onda", "pratica"]):
        positions = group.dropna(subset=["posizione"])
        reported = group[group.religioso.isin([1, 2, 3] if election == E89 else [1, 2, 3, 4])]
        rows.append(dict(elezione=election, onda=wave, pratica=practice, n_intervistati=len(group),
                         n_posizione=len(positions), posizione_media=np.average(positions.posizione, weights=positions.peso),
                         n_religiosita=len(reported), religiosi_pct=(100 * np.average(reported.religioso.eq(1), weights=reported.peso)
                                                                   if len(reported) else np.nan)))
    return pd.DataFrame(rows)


def association(group, outcomes, controls):
    factors = group[controls].astype(object).fillna("Mancante")
    factors.insert(0, "pratica", pd.Categorical(group.pratica, categories=BASE_PRACTICE))
    encoded = pd.get_dummies(factors, drop_first=True, dtype=float)
    assert encoded.columns[:2].tolist() == [f"pratica_{label}" for label in BASE_PRACTICE[1:]]
    x = np.column_stack([np.ones(len(group)), encoded.to_numpy()])
    w = group.peso.to_numpy()
    assert np.linalg.matrix_rank(x) == x.shape[1]
    influence = (np.linalg.inv(x.T @ (w[:, None] * x)) @ x.T) * w
    n, k = x.shape
    for label, y in outcomes.items():
        beta = influence @ y
        residual = y - x @ beta
        for practice, reference, effect, weights in [
            ("Saltuaria", "Rara o mai", beta[1], influence[1]),
            ("Settimanale", "Rara o mai", beta[2], influence[2]),
            ("Settimanale", "Saltuaria", beta[2] - beta[1], influence[2] - influence[1]),
        ]:
            se = np.sqrt(np.sum((weights * residual) ** 2) * n / (n - k))
            yield dict(partito=label, pratica=practice, riferimento=reference, stima_pp=100 * effect,
                       ci_basso_pp=100 * (effect - 1.96 * se), ci_alto_pp=100 * (effect + 1.96 * se), n=n)


def adjusted_results(data):
    catholic = data.query("cattolico and pratica.notna() and partito.notna()").copy()
    catholic["orientamento"] = catholic.posizione.map(IDEOLOGY)
    catholic["orientamento_10"] = catholic.posizione.map(lambda value: str(int(value)) if pd.notna(value) else "Mancante")
    demographic = ["area", "eta", "sesso", "istruzione", "lavoro", "onda"]
    rows = []
    for election, group in catholic.groupby("elezione"):
        for scope in ["Italia", "Nord"]:
            g = group if scope == "Italia" else group[group.area.isin(["Nord-ovest", "Nord-est"])]
            for model, controls in [("Grezzo", []), ("Sociodemografico", demographic),
                                    ("Sociodemografico e orientamento", demographic + ["orientamento"]),
                                    ("Sociodemografico e orientamento a 10 valori", demographic + ["orientamento_10"])]:
                endpoints = {p: g.partito.eq(p).astype(float).to_numpy() for p in
                             ["PPI", "Forza Italia", "Lega Nord", "AN", "PDS e RC"]}
                endpoints["PPI e Patto/Segni"] = g.partito.isin(["PPI", "Patto e Segni"]).astype(float).to_numpy()
                for result in association(g, endpoints, controls):
                    rows.append(dict(elezione=election, campione=scope, specifica=model, **result))
    return pd.DataFrame(rows)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("ees1989", type=Path, help="File Stata ZA2320.dta")
    parser.add_argument("ees1994", type=Path, help="File Stata ZA2865.dta")
    args = parser.parse_args()
    a = load_1989(args.ees1989)
    b = load_1994(args.ees1994)
    for filename, frame in {
        "quote-per-pratica.csv": summary_profiles(a, b),
        "identita-e-autocollocazione.csv": religious_identity(a, b),
        "associazioni-aggiustate-1994.csv": adjusted_results(b),
    }.items():
        frame.to_csv(HERE / filename, index=False, float_format="%.6f")


if __name__ == "__main__":
    main()
