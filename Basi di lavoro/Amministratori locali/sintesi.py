from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from base import ROOT, OUT, TOWNS
from analisi import memberships, save

AREAS = ["Meratese", "Nucleo meratese", "Olgiate Molgora", "Brianza centrale allargata", "Vimercatese", "Dieci province"]
COLORS = dict(zip(AREAS, ["#0b6d69", "#459998", "#a74431", "#735487", "#395d9a", "#607176"]))
PAPER = "#f6f3eb"
INK = "#26333c"


def compare_codes():
    cols = ["anno", "ambito", "istat2026", "SIGLA_PROVINCIA", "partito", "data_elezione",
            "ruolo", "id_persona", "sede_storica"]
    data = pd.read_parquet(OUT / "cariche-annuali.parquet", columns=cols)
    d = data[data.ambito & data.anno.eq(1995) & data.ruolo.eq("consigliere") &
             data.data_elezione.dt.year.eq(1995) & data.id_persona.notna()]
    d = d.drop_duplicates(["sede_storica", "id_persona", "partito"])
    d = d.merge(TOWNS[["istat2026", "provincia2026"]], on="istat2026", validate="m:1")
    tab = pd.crosstab([d.SIGLA_PROVINCIA, d.provincia2026], d.partito)
    tab["totale"] = tab.sum(axis=1)
    save(tab.reset_index(), "lessico-provinciale-consiglieri-1995")


def make_figure():
    q = pd.read_csv(OUT / "primo-rinnovo-per-dimensione.csv")
    v = pd.read_csv(OUT / "voto-per-area.csv")
    v = v[v.famiglia.eq("camera") & v.anno.between(1994, 2006)]
    fig = plt.figure(figsize=(12.4, 8.6), layout=None, facecolor=PAPER)
    fig.text(.09, .942, "Rinnovi comunali e voto alla Camera", color=INK, fontsize=26,
             fontweight="bold", ha="left")
    fig.text(.09, .899, "Dieci province della Grande Milano · analisi esplorativa · 1993–2006",
             color="#566673", fontsize=11, ha="left")
    top = fig.add_axes([.09, .47, .83, .365], facecolor=PAPER)
    top.axhline(0, color="#829298", linewidth=1.1)
    for name in AREAS[:-1]:
        t = v[v.area.eq(name)]
        top.plot(t.anno, t.saldo_relativo_dieci_province, color=COLORS[name],
                 linewidth=2.3, marker="o", markersize=4, label=name)
    top.set_xticks(sorted(v.anno.unique()))
    top.set_ylabel("Scarto dalle dieci province (punti)", color=INK, fontsize=10)
    top.set_title("Saldo di lista sinistre − destre, rispetto al riferimento territoriale",
                  color=INK, loc="left", fontsize=12, fontweight="bold", pad=15)
    top.legend(ncol=3, loc="lower left", bbox_to_anchor=(-.01, -.22),
               frameon=False, labelcolor=INK, fontsize=9, columnspacing=1.3)
    top.set_ylim(-14, 14)
    top.grid(axis="y", color="#d9d9cc", alpha=.85, linewidth=.75)
    for edge in top.spines.values():
        edge.set_visible(False)
    top.tick_params(length=0, colors=INK)

    bottom = fig.add_axes([.34, .095, .58, .244], facecolor=PAPER)
    for y, name in enumerate(reversed(AREAS)):
        g = q[q.area.eq(name)]
        n = g.comuni_storici.sum()
        share = 100 * (g.quota_coorti_pre1993 * g.comuni_storici).sum() / n
        bottom.barh(y, share, height=.54, color=COLORS[name])
        pct = f"{share:.1f}".replace(".", ",")
        count = "1 comune storico" if n == 1 else f"{n:,} comuni storici".replace(",", " ")
        bottom.text(share + .65, y, f"{pct}%  ·  {count}",
                    fontsize=9, va="center", color=INK)
    bottom.set_xlim(0, 51)
    bottom.set_yticks(range(len(AREAS)), labels=reversed(AREAS), color=INK)
    bottom.tick_params(axis="both", length=0, colors=INK)
    bottom.set_xticks([])
    bottom.set_title("Già osservati entro il 1992, al primo rinnovo dopo la riforma",
                     fontweight="bold", loc="left", color=INK, fontsize=12, pad=13)
    for edge in bottom.spines.values():
        edge.set_visible(False)
    fig.text(.09, .039, "Medie comunali semplici per la continuità. Voto ponderato per voti validi. Fonti DAIT, Eligendo e basi dell’atlante.",
             color="#566673", fontsize=9, ha="left")
    fig.savefig(OUT / "rinnovi-e-voto.png", dpi=165, facecolor=PAPER)
    plt.close(fig)


def verify():
    universe = pd.read_csv(OUT / "comune-anno.csv", dtype={"istat2026": str})
    person_year = pd.read_parquet(OUT / "persona-anno.parquet", columns=["id_persona", "anno"])
    elections = pd.read_csv(OUT / "comune-elezione-eligendo.csv", dtype={"istat2026": str})
    ref = pd.read_csv(OUT / "referendum-storici.csv")
    context = pd.read_csv(OUT / "comune-analisi-integrata.csv", dtype={"istat2026": str})
    for tbl in ("fonti-amministratori.csv", "fonti-eligendo.csv"):
        manifest = pd.read_csv(ROOT / tbl)
        assert manifest.byte.gt(0).all() and manifest.sha256_o_errore.str.fullmatch(r"[a-f0-9]{64}").all()
    assert len(universe) == 1243 * 25 and not universe.duplicated(["istat2026", "anno"]).any()
    assert set(elections.istat2026) == set(universe.istat2026)
    assert not person_year.duplicated(["id_persona", "anno"]).any()
    assert not elections.duplicated(["istat2026", "PROVINCIA", "COMUNE", "data", "turno"]).any()
    assert ref[["NUMVOTISI", "NUMVOTINO"]].notna().all().all()
    assert context.istat2026.is_unique and len(context) == 1243
    assert context.si_aborto_1981_mpv.notna().sum() > 1200
    print("Verifiche superate:", len(person_year), "persona-anno,", len(universe), "comune-anno,",
          len(elections), "comune-elezione-turno")


if __name__ == "__main__":
    verify()
    compare_codes()
    make_figure()
