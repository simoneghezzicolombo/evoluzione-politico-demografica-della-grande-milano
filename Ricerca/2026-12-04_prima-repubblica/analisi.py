"""Historical vote and two independent benchmarks based on surveys."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
RAY_URL = "https://github.com/chesdata/chesdata.github.io/releases/download/ches-europe/1984-1999_dataset_means.csv"
RAY_SHA = "a548b60fdd60c6bed971f7efcb677bc58bc9d55372ced1417a0acb666a94a30e"
BASE = "Dieci province"
BARNES = {
    # Chamber list: (mean placement by all respondents, number who placed party).
    "Pci": (12.4, 1958), "Psiup": (16.8, 1650), "Psu": (32.7, 1875),
    "Pri": (51.1, 1688), "Dc": (55.3, 1990), "Pli": (72.1, 1739),
    "Pdium": (74.8, 1600), "Msi": (78.0, 1744),
}
RAY_LINKS = {
    "europee_1984": {
        "DC": (801,), "PCI": (802,), "PSI": (804,), "MSI-DN": (805,),
        "PLI-PRI": (810, 806), "PSDI": (807,), "P.RAD": (813,), "DEM.PROL": (816,),
    },
    "camera_1992": {
        "Dc": (801,), "Pds": (802,), "Rifondazione Comunista": (803,),
        "Psi": (804,), "Msi-Dn": (805,), "Pri": (806,), "Psdi": (807,),
        "Federazione dei Verdi": (808,), "Pli": (810,), "Lega Lombarda": (811,),
        "La Rete-Mov.Dem.": (812,), "Lista Pannella": (813,),
    },
    "camera_1996": {
        "Pop-Svp-Pri-Ud-Prodi": (801,), "Pds": (802,),
        "Rifondazione Comunista": (803,), "Alleanza Nazionale": (805,),
        "Federazione dei Verdi": (808,), "Lega Nord": (811,),
        "Pannella-Sgarbi": (813,), "Ccd-Cdu": (814,), "Forza Italia": (815,),
    },
}
RAY_PROXY = {
    "PLI-PRI": "Media semplice delle due componenti",
    "Pop-Svp-Pri-Ud-Prodi": "PPI come proxy della lista comune",
    "Pannella-Sgarbi": "Lista Pannella come proxy della lista comune",
    "Ccd-Cdu": "CCD come proxy della lista comune",
}

parser = ArgumentParser()
parser.add_argument("--ray", type=Path, help="Local copy of the official Ray–CHES CSV")
args = parser.parse_args()
raw = args.ray.read_bytes() if args.ray else urlopen(RAY_URL, timeout=30).read()
if sha256(raw).hexdigest() != RAY_SHA:
    raise ValueError("File Ray–CHES diverso dalla versione verificata.")
ray = pd.read_csv(BytesIO(raw))
ray = ray[ray.it.eq(1)].set_index(["year", "party_id"], verify_integrity=True)

votes = pd.read_csv(
    REPO / "Basi di lavoro/Mosaico10PV/voti-di-lista-1946-2024.csv",
    sep=";", dtype={"Codice Istat": str},
)
groups = pd.read_csv(REPO / "Ricerca/2026-12-03_cluster/comuni.csv", dtype={"istat": str})
assert set(votes["Codice Istat"]) == set(groups.istat)
areas = {
    BASE: groups.istat,
    "Meratese": groups.loc[groups.Meratese, "istat"],
    "Brianza centrale": groups.loc[groups["Brianza centrale allargata"], "istat"],
}
for name in ("Merate", "Olgiate Molgora", "Vimercate", "Monza", "Milano"):
    areas[name] = groups.loc[groups.Comune.eq(name), "istat"]
counts = pd.concat({
    name: votes.loc[votes["Codice Istat"].isin(ids)].groupby(["elezione", "lista"]).voti.sum()
    for name, ids in areas.items()
}, names=["territorio"]).rename("voti").reset_index()

dc = counts[counts.elezione.str.startswith(("assemblea_", "camera_"))].copy()
dc["anno"] = dc.elezione.str[-4:].astype(int)
dc = dc[dc.anno.le(1992)]
dc["voti_dc"] = dc.voti.where(dc.lista.str.casefold().eq("dc"), 0)
dc = dc.groupby(["territorio", "anno", "elezione"], as_index=False)[["voti", "voti_dc"]].sum()
dc["dc_pct"] = 100 * dc.voti_dc / dc.voti
dc["scarto_dc_pp"] = dc.dc_pct - dc.anno.map(dc[dc.territorio.eq(BASE)].set_index("anno").dc_pct)
assert dc.groupby("territorio").size().eq(12).all()
dc.to_csv(HERE / "voto-dc-1946-1992.csv", index=False, float_format="%.6f")

links = [
    dict(elezione="camera_1968", lista=label, scala="sinistra–destra Barnes",
         posizione=value, intervistati=n, id_ray="", metodo="Diretto")
    for label, (value, n) in BARNES.items()
]
for election, labels in RAY_LINKS.items():
    year = int(election[-4:])
    for label, ids in labels.items():
        scores = ray.loc[[(year, party_id) for party_id in ids], "position"]
        assert scores.notna().all()
        links.append(dict(elezione=election, lista=label, scala="integrazione europea Ray",
                          posizione=scores.mean(), intervistati=None,
                          id_ray="+".join(map(str, ids)), metodo=RAY_PROXY.get(label, "Diretto")))
links = pd.DataFrame(links)
links["intervistati"] = links.intervistati.astype("Int64")
assert len(counts[counts.territorio.eq(BASE)].merge(links, on=["elezione", "lista"])) == len(links)
links.to_csv(HERE / "raccordo-sondaggi-voti.csv", index=False, float_format="%.6f")

bench = counts[counts.elezione.isin(links.elezione)].merge(
    links.drop(columns=["scala", "intervistati", "id_ray"]), on=["elezione", "lista"], how="left",
    validate="many_to_one",
)
rows = []
for (election, area), frame in bench.groupby(["elezione", "territorio"]):
    row = {"elezione": election, "territorio": area, "voti": frame.voti.sum()}
    for suffix, valid in (
        ("", frame.posizione.notna()), ("_dirette", frame.metodo.eq("Diretto")),
        ("_tre_maggiori", frame.lista.isin(["Dc", "Pci", "Psu"]) & frame.posizione.notna()),
    ):
        subset = frame.loc[valid]
        if suffix == "_tre_maggiori" and election != "camera_1968":
            continue
        row["voti_raccordati" + suffix] = subset.voti.sum()
        row["copertura_pct" + suffix] = 100 * subset.voti.sum() / row["voti"]
        row["punteggio" + suffix] = (subset.voti * subset.posizione).sum() / subset.voti.sum()
    rows.append(row)
summary = pd.DataFrame(rows)
base = summary[summary.territorio.eq(BASE)].set_index("elezione")
for suffix in ("", "_dirette", "_tre_maggiori"):
    summary["scarto" + suffix] = summary["punteggio" + suffix] - summary.elezione.map(
        base["punteggio" + suffix]
    )
summary.to_csv(HERE / "profili-sondaggi-territori.csv", index=False, float_format="%.6f")

# The index gap is the sum of share gaps multiplied by survey positions centered on the DC.
barnes = bench.loc[bench.elezione.eq("camera_1968") & bench.posizione.notna()].copy()
barnes["quota_raccordati"] = barnes.voti / barnes.groupby("territorio").voti.transform("sum")
reference = barnes[barnes.territorio.eq(BASE)].set_index("lista").quota_raccordati
barnes["contributo"] = (barnes.quota_raccordati - barnes.lista.map(reference)) * (barnes.posizione - 55.3)
sums = barnes.groupby("territorio").contributo.sum()
gaps = summary[summary.elezione.eq("camera_1968")].set_index("territorio").scarto
assert sums.sub(gaps).abs().max() < 1e-10
barnes.drop(columns="metodo").to_csv(HERE / "contributi-per-lista-1968.csv", index=False, float_format="%.6f")

paper, ink, muted = "#f7f3e8", "#233632", "#53665f"
color = {
    BASE: "#596169", "Meratese": "#126b61", "Brianza centrale": "#a4661d",
    "Merate": "#346d8a", "Olgiate Molgora": "#6e4a77", "Vimercate": "#9d3e51",
}
fig, (a, b) = plt.subplots(1, 2, figsize=(13.2, 6.1), gridspec_kw={"width_ratios": [1.32, 1]})
fig.patch.set_facecolor(paper)
fig.subplots_adjust(left=.075, right=.95, top=.69, bottom=.22, wspace=.52)
fig.text(.072, .928, "La Brianza prima del 1994", fontsize=32, fontfamily="DejaVu Serif", color=ink)
fig.text(.075, .865, "Dal voto della Costituente a una prima misura indipendente della posizione dei partiti",
         fontsize=11, color=muted)
for ax in (a, b):
    ax.set_facecolor(paper)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, colors=muted, pad=6, labelsize=10)
    ax.set_axisbelow(True)
a.set_title("Quanto pesava la DC", loc="left", color=ink, fontsize=15, fontweight="bold", pad=28)
a.text(0, 1.035, "Voto di lista · quota dei validi", transform=a.transAxes, color=muted, fontsize=10)
for name in (BASE, "Brianza centrale", "Meratese"):
    frame = dc.loc[dc.territorio.eq(name)].sort_values("anno")
    a.plot(frame.anno, frame.dc_pct, "-o", label=name, color=color[name], lw=2.2, ms=4.5)
a.set_xticks([1946, 1958, 1968, 1979, 1992])
a.set_ylim(20, 72)
a.set_yticks([20, 30, 40, 50, 60, 70], labels=[f"{x}%" for x in range(20, 71, 10)])
a.grid(axis="y", color="#dad6ca")
a.legend(loc="upper left", bbox_to_anchor=(-.018, -.16), frameon=False, ncol=3, fontsize=9)
b.set_title("Dove cade il voto nel 1968", loc="left", color=ink, fontsize=15, fontweight="bold", pad=28)
b.text(0, 1.035, "Scarto dalle dieci province · positivo = più a destra",
       transform=b.transAxes, color=muted, fontsize=9.6)
order = ["Olgiate Molgora", "Merate", "Meratese", "Brianza centrale", "Vimercate"]
b.set_yticks(range(len(order)), order)
b.invert_yaxis()
b.set_xlim(-1.28, 6.4)
b.xaxis.set_major_locator(MultipleLocator(1))
b.grid(axis="x", color="#e2ded1")
b.axvline(0, color="#6e766f", lw=1.1)
for y, name in enumerate(order):
    value = gaps[name]
    b.hlines(y, 0, value, color=color[name], lw=2, alpha=.72)
    b.scatter(value, y, color=color[name], s=40, zorder=3)
    offset, align = (.16, "left") if value >= 0 else (-.16, "right")
    label = f"{value:+.1f}".replace(".", ",").replace("-", "−")
    b.text(value + offset, y, label, ha=align, va="center", color=ink, fontsize=10)
fig.text(.075, .075, "1968 · Collocazioni date dagli intervistati nell’indagine nazionale, ponderate con i voti locali.",
         color=muted, fontsize=9.1)
fig.text(.075, .036, "Fonti  Ministero dell’Interno, dati armonizzati del progetto  ·  Samuel H. Barnes, tabella II",
         color=muted, fontsize=8.5)
fig.savefig(HERE / "prima-del-1994.png", dpi=180)
