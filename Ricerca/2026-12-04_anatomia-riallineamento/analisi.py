"""Decompose territorial gaps by election, bloc, and party family."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ATLAS = REPO / "Basi di lavoro/Mosaico10PV"
YEARS = (1987, 1992, 1994, 1996, 2001)
PERIODS = ((1987, 1992), (1992, 1994), (1994, 1996), (1996, 2001), (1994, 2001))
BASE = "Dieci province"
CORE = "Brianza centrale"
CAPITALS = {"Novara", "Varese", "Como", "Milano", "Bergamo", "Pavia", "Cremona", "Lecco", "Lodi", "Monza"}
EARLY = {
    "Dc": "dc", "Lega Lombarda": "lega", "Pci": "pci", "Pds": "pds_ds",
    "Rifondazione Comunista": "prc_pdci", "Psi": "psi", "Msi-Dn": "destra_post_msi",
    "Pri": "laici", "Psdi": "laici", "Pli": "laici",
}

votes = pd.read_csv(ATLAS / "voti-di-lista-1946-2024.csv", sep=";", dtype={"Codice Istat": str})
votes = votes[votes.elezione.isin([f"camera_{year}" for year in YEARS])].rename(columns={"Codice Istat": "istat"})
votes["anno"] = votes.elezione.str[-4:].astype(int)
taxonomy = pd.read_csv(ATLAS / "classificazione-saldo-storico-rivista.csv", sep=";")
taxonomy.columns = ["elezione", "lista", "segno"]
votes = votes.merge(taxonomy, on=["elezione", "lista"], validate="many_to_one", how="left")
assert votes.segno.notna().all()
family = pd.read_csv(REPO / "Ricerca/2026-12-03_cattolicesimo/risultati/classificazione-liste.csv")
votes = votes.merge(family[["anno", "lista", "famiglia"]], on=["anno", "lista"], validate="many_to_one", how="left")
early = votes.anno.lt(1994)
votes.loc[early, "famiglia"] = votes.loc[early, "lista"].map(EARLY)
votes["famiglia"] = votes.famiglia.fillna(votes.segno.map({-1: "altre_destra", 0: "altre_neutrali", 1: "altre_sinistra"}))
assert not (votes.famiglia.isna()).any()
votes["sinistra"] = votes.voti.where(votes.segno.eq(1), 0)
votes["destra"] = votes.voti.where(votes.segno.eq(-1), 0)
votes["altre"] = votes.voti.where(votes.segno.eq(0), 0)
votes["saldo"] = votes.sinistra - votes.destra
votes["saldo_popolari_separati"] = votes.saldo.where(votes.famiglia.ne("popolari"), 0)
votes["saldo_lega_sempre_destra"] = votes.saldo.where(votes.famiglia.ne("lega"), -votes.voti)

units = ["voti", "sinistra", "destra", "altre", "saldo", "saldo_popolari_separati", "saldo_lega_sempre_destra"]
municipal = votes.groupby(["istat", "anno"])[units].sum().reset_index()
complete = municipal.groupby("istat").anno.nunique()
complete = complete.index[complete.eq(len(YEARS))]
groups = pd.read_csv(REPO / "Ricerca/2026-12-03_cluster/comuni.csv", dtype={"istat": str}).set_index("istat")
group = {
    BASE: groups.index,
    "Dieci province senza Milano": groups.index[groups.Comune.ne("Milano")],
    "Dieci province senza capoluoghi": groups.index[~groups.Comune.isin(CAPITALS)],
    CORE: groups.index[groups["Brianza centrale allargata"] & ~groups.Meratese],
    "Meratese": groups.index[groups.Meratese],
    "Vimercatese": groups.index[groups.Vimercatese],
}
for town in ("Milano", "Monza", "Vimercate", "Merate", "Olgiate Molgora", "Seregno", "Busto Arsizio"):
    group[town] = groups.index[groups.Comune.eq(town)]

tables, f_tables = [], []
for name, members in group.items():
    selected = votes[votes.istat.isin(members.intersection(complete))]
    totals = selected.groupby("anno").voti.sum()
    shares = 100 * selected.groupby("anno")[units[1:]].sum().div(totals, axis=0)
    assert np.allclose(shares[["sinistra", "destra", "altre"]].sum(axis=1), 100)
    tables.append(shares.assign(territorio=name, comuni=selected.groupby("anno").istat.nunique(), validi=totals))
    f_counts = selected.groupby(["anno", "famiglia"])[["voti", "saldo"]].sum()
    f_share = 100 * f_counts.div(totals.reindex(f_counts.index.get_level_values("anno")).to_numpy(), axis=0)
    f_share = f_share.rename(columns={"voti": "quota", "saldo": "contributo_saldo"})
    assert np.allclose(f_share.groupby("anno").contributo_saldo.sum(), shares.saldo)
    f_tables.append(f_share.assign(territorio=name))

levels = pd.concat(tables).reset_index().set_index(["territorio", "anno"]).sort_index()
family_levels = pd.concat(f_tables).reset_index().set_index(["territorio", "anno", "famiglia"]).sort_index()
levels.to_csv(HERE / "saldi-e-quote.csv", float_format="%.8f")
family_levels.to_csv(HERE / "famiglie-e-contributi.csv", float_format="%.8f")

comparisons = [(name, BASE) for name in ("Meratese", CORE, "Vimercate", "Merate", "Olgiate Molgora", "Milano")]
comparisons += [("Meratese", name) for name in (CORE, "Dieci province senza Milano", "Dieci province senza capoluoghi")]
comparisons += [("Vimercate", "Meratese")]
rows = []
for place, ref in comparisons:
    first, second = levels.loc[place], levels.loc[ref]
    for begin, end in PERIODS:
        left = first.loc[end] - first.loc[begin]
        right = second.loc[end] - second.loc[begin]
        gap = left - right
        assert np.isclose(gap.saldo, gap.sinistra - gap.destra)
        rows.append({
            "territorio": place, "riferimento": ref, "da": begin, "a": end,
            "scarto_iniziale": first.loc[begin, "saldo"] - second.loc[begin, "saldo"],
            "scarto_finale": first.loc[end, "saldo"] - second.loc[end, "saldo"],
            "variazione_locale_assoluta": left.saldo, "variazione_riferimento": right.saldo,
            "variazione_scarto": gap.saldo, "contributo_sinistra": gap.sinistra,
            "contributo_destra": -gap.destra, "variazione_quota_altre": gap.altre,
            "variazione_con_popolari_separati": gap.saldo_popolari_separati,
            "variazione_con_lega_sempre_destra": gap.saldo_lega_sempre_destra,
        })
pd.DataFrame(rows).to_csv(HERE / "scomposizione-per-fase.csv", index=False, float_format="%.8f")

# Descriptive association with the share of out-commuters going to Milan in 1991.
panel = pd.read_csv(REPO / "Ricerca/2026-12-03_cattolicesimo/risultati/pannello-comunale.csv", dtype={"istat2026": str}).set_index("istat2026")
series = municipal.pivot(index="istat", columns="anno", values=["saldo", "voti"]).dropna()
scores = 100 * series.saldo / series.voti
milan = groups.index[groups.Comune.eq("Milano")][0]
panel["km_milano"] = np.hypot(panel.est_km - panel.loc[milan, "est_km"], panel.nord_km - panel.loc[milan, "nord_km"])
panel["km_milano_quadro"] = panel.km_milano ** 2
outcomes = []
for begin, end in PERIODS:
    label = f"{begin}–{end}"
    panel[label] = scores[end] - scores[begin]
    outcomes.append(label)
mobility = "pendolari_milano_1991"
geo = ["km_milano", "km_milano_quadro", "log_pop_1991", "densita_1991"]
pre = ["dc_1992", "pds_prc_1992", "lega_storica_1992", "psi_1992", "dc_erosione_87_92"]
social = ["impiegati", "autonomi", "laurea", "manif_residenti"]
specs = {
    "Semplice": [mobility],
    "Entro provincia e geografia": [mobility, *geo],
    "Con storia elettorale e struttura sociale": [mobility, *geo, *pre, *social],
}
# The pre-transition comparison only uses geography and the simple specification.
sample = panel.drop(index=milan).dropna(subset=[*outcomes, mobility, *geo, *pre, *social, "provincia"]).copy()

def mobility_design(data, name):
    design = data[specs[name]].copy()
    design[mobility] /= 10
    design["costante"] = 1.0
    if name != "Semplice":
        design = design.join(pd.get_dummies(data.provincia, drop_first=True, dtype=float))
    return design.to_numpy(dtype=float)


def mobility_slope(design, outcome):
    beta, _, rank, _ = np.linalg.lstsq(design, outcome, rcond=None)
    assert rank == design.shape[1]
    return beta[0]


coefs = []
for name in specs:
    design = mobility_design(sample, name)
    for label in outcomes:
        if label == "1987–1992" and name.startswith("Con storia"):
            continue
        coefs.append({"specifica": name, "periodo": label, "comuni": len(sample),
                      "pp_per_dieci_pp_pendolarismo": mobility_slope(design, sample[label])})
pd.DataFrame(coefs).to_csv(HERE / "pendolarismo-1991-associazioni.csv", index=False, float_format="%.8f")

commute = pd.read_csv(ATLAS / "pendolarismo-storico-verso-milano-1991-2011.csv", sep=";", dtype={"Codice Istat": str})
commute = commute[commute.Anno.eq(1991)].set_index("Codice Istat")
flows = []
for name, members in group.items():
    rows = commute.loc[commute.index.intersection(members).intersection(complete)]
    den = rows["Pendolari lavoro fuori comune"].sum()
    num = rows["Pendolari lavoro verso Milano"].sum()
    flows.append({"territorio": name, "comuni": len(rows), "pendolari_fuori_comune": den,
                  "pendolari_verso_milano": num, "quota_su_pendolari_fuori_comune": 100*num/den})
pd.DataFrame(flows).to_csv(HERE / "pendolarismo-1991-territori.csv", index=False, float_format="%.8f")

# Check whether the estimated 1994–2001 association hinges on a province or distant towns.
checks = [("Tutti", sample), ("15–50 km in linea d'aria", sample[sample.km_milano.between(15, 50)])]
checks.extend((f"Senza provincia di {province}", sample[sample.provincia.ne(province)])
              for province in sorted(sample.provincia.unique()))
pd.DataFrame([{"campione": name, "comuni": len(part), "pp_per_dieci_pp_pendolarismo": mobility_slope(
                  mobility_design(part, "Con storia elettorale e struttura sociale"), part["1994–2001"])}
              for name, part in checks]).to_csv(
    HERE / "pendolarismo-1991-sensibilita.csv", index=False, float_format="%.8f"
)

paper, ink, muted = "#f7f3e8", "#203833", "#50635e"
fig, (a, b) = plt.subplots(1, 2, figsize=(12.9, 5.85), gridspec_kw={"width_ratios": [1.24, 1]})
fig.patch.set_facecolor(paper)
fig.subplots_adjust(left=.074, right=.95, top=.69, bottom=.22, wspace=.29)
fig.text(.072, .928, "Come si apre il divario", fontsize=31, fontfamily="DejaVu Serif", color=ink)
fig.text(.075, .852, "Camera · stessi comuni dal 1987 al 2001 · saldi ponderati con i voti di lista",
         fontsize=11, color=muted)
palette = {"Vimercate": "#33597b", "Meratese": "#126b61", CORE: "#a36523"}
for ax in (a, b):
    ax.set_facecolor(paper)
    ax.spines[:].set_visible(False)
    ax.grid(axis="y", color="#dad6ca", linewidth=.8)
    ax.axhline(0, color="#8f9a91", linewidth=1)
    ax.tick_params(length=0, colors=muted, pad=6)
    ax.set_axisbelow(True)
    ax.axvline(1994, color="#9b9686", linewidth=.8, linestyle=(0, (3, 3)))
    ax.set_xticks(YEARS)
a.set_title("Tre traiettorie elettorali", loc="left", fontsize=15, color=ink, fontweight="bold", pad=23)
a.text(0, 1.026, "Scarto dalle dieci province · punti percentuali", transform=a.transAxes,
       fontsize=9.6, color=muted)
for name, color in palette.items():
    line = levels.loc[name].saldo - levels.loc[BASE].saldo
    a.plot(line.index, line, "-o", linewidth=2.1, markersize=4.5, color=color, label=name)
a.legend(loc="upper left", bbox_to_anchor=(-.018, -.16), frameon=False, fontsize=9, ncol=3)
b.set_title("Il peso delle liste popolari", loc="left", fontsize=15, color=ink, fontweight="bold", pad=23)
b.text(0, 1.026, "Meratese meno Brianza centrale · punti percentuali", transform=b.transAxes,
       fontsize=9.6, color=muted)
pair = levels.loc["Meratese"] - levels.loc[CORE]
b.plot(pair.index, pair.saldo, "-o", color=palette["Meratese"], linewidth=2.1, markersize=4.5,
       label="Saldo dell’atlante")
b.plot(pair.index, pair.saldo_popolari_separati, "--o", color="#96673b", linewidth=2.0, markersize=4,
       label="Liste popolari separate")
b.legend(loc="upper left", bbox_to_anchor=(-.018, -.16), frameon=False, fontsize=9, ncol=2)
fig.text(.075, .043, "La simulazione assegna peso zero alle liste popolari e conserva tutti i voti validi al denominatore.",
         color=muted, fontsize=9)
fig.savefig(HERE / "come-si-apre-il-divario.png", dpi=180)
