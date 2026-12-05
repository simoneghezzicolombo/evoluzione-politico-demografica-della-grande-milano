"""Draw the complete timelines without joining different families of elections."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
data = pd.read_csv(HERE / "serie-completa-1946-2026.csv")
data["anno"] = data.consultazione.str.extract(r"_(\d{4})(?:_|$)")[0].astype(int)
data["famiglia"] = data.consultazione.str.split("_").str[0]
palette = {
    "Milano": "#4d5475", "Vimercate": "#176f75", "Olgiate Molgora": "#885483",
    "Meratese": "#267e49", "Brianza centrale allargata": "#b07135",
}
LABEL = {"Brianza centrale allargata": "Brianza centrale"}
PAPER, INK, SOFT, GRID = "#f8f4eb", "#223831", "#53665f", "#ddd8cb"

def skin(fig, axes, title, description):
    fig.patch.set_facecolor(PAPER)
    fig.text(.067, .943, title, fontsize=32, fontfamily="DejaVu Serif", color=INK)
    fig.text(.069, .902, description, color=SOFT, fontsize=11)
    for ax in np.ravel(axes):
        ax.set_facecolor(PAPER)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, labelcolor=SOFT, pad=5, labelsize=10)
        ax.grid(axis="y", color=GRID, lw=.8)
        ax.set_axisbelow(True)
        ax.axhline(0, color="#7d8983", lw=.9, zorder=1)
    handles = [Line2D([0], [0], color=c, linewidth=2.3, label=LABEL.get(n,n)) for n, c in palette.items()]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(.064,.876), frameon=False, ncol=5,
               fontsize=10.4, columnspacing=1.6)

def title(ax, text, subtitle):
    ax.set_title(text, loc="left", fontsize=15, color=INK, fontweight="bold", pad=23)
    ax.text(0, 1.029, subtitle, transform=ax.transAxes, color=SOFT, fontsize=9.4)

fig, axes = plt.subplots(3, 1, figsize=(13.5, 11.6), gridspec_kw={"height_ratios":[1.10,1.10,.86]})
fig.subplots_adjust(left=.085, right=.953, top=.786, bottom=.125, hspace=.65)
skin(fig, axes, "Il voto rispetto alle dieci province",
     "Ricostruzione dal 1946 al 2026 · valori in deviazioni standard comunali · zero = riferimento delle dieci province")
a,b,c = axes
title(a, "Costituente e Camera", "Saldo dell’atlante · in alto più a sinistra")
title(b, "Europee", "Saldo dell’atlante · in alto più a sinistra")
title(c, "Referendum", "In alto più voti per la risposta indicata o più partecipazione, a seconda del quesito")
balance = data[data.indicatore.eq("Saldo atlante")]
for name, color in palette.items():
    for ax, family in ((a, ("assemblea", "camera")), (b, ("europee",))):
        line = balance[balance.territorio.eq(name) & balance.famiglia.isin(family)].sort_values("anno")
        observed = line[line.anno.ne(1946)]
        ax.plot(observed.anno, observed.scarto_standardizzato, color=color, lw=2.2, marker="o", ms=3.8, zorder=3)
        if family[0] == "assemblea":
            first = line[line.anno.eq(1946)]
            ax.scatter(first.anno, first.scarto_standardizzato, c=color, marker="s", s=28, zorder=4)
for ax in (a,b):
    ax.set_ylim(-1.6,2.4)
    ax.set_yticks([-1,0,1,2])
    ax.axvline(1994, color="#8f8b7f", lw=.8, ls=(0,(3,3)))
a.set_xticks([1946,1953,1963,1972,1979,1987,1994,2001,2008,2013,2022])
b.set_xticks([1979,1984,1989,1994,1999,2004,2009,2014,2019,2024])
ref_names = ["No all’abrogazione del divorzio","No al quesito restrittivo sull’aborto",
             "Sì al quesito radicale sull’aborto","Sì alla riforma costituzionale",
             "Affluenza cittadinanza","No sulla giustizia"]
x = np.arange(len(ref_names))
for order,(name,color) in enumerate(palette.items()):
    sample = data[data.territorio.eq(name)].set_index("indicatore")
    ref = sample.loc[ref_names,"scarto_standardizzato"]
    c.scatter(x + (order-2)*.105, ref, color=color, s=35, zorder=3)
c.set_xticks(x, ["1974\nDivorzio · No\nall’abrogazione","1981\nAborto · No al\nquesito restrittivo",
                 "1981\nAborto · Sì al\nquesito radicale","2016\nRiforma costituzionale\nSì",
                 "2025\nCittadinanza\nAffluenza","2026\nGiustizia\nNo"])
c.set_xlim(-.48,5.48)
c.set_yticks([-1,0,1,2])
fig.text(.087,.039,"La linea dell’atlante usa il saldo rivisto. Nel 1994 cambiano l’offerta dei partiti e la composizione dei poli.",
         color=SOFT,fontsize=9.4)
fig.savefig(HERE / "01-serie-elettorali-1946-2026.png", dpi=180)
plt.close(fig)

fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.0))
fig.subplots_adjust(left=.085, right=.954, top=.755, bottom=.147, hspace=.51, wspace=.23)
skin(fig, axes, "Quattro misure del voto dal 1999",
     "CHES · scarto dalle dieci province · cerchi Camera, quadrati Europee · simboli vuoti per ondate di altri anni")
for ax, indicator, head, sub in zip(axes.flat,
        ["CHES generale", "CHES economia", "CHES valori", "CHES integrazione europea"],
        ["Sinistra–destra generale", "Economia", "Valori socioculturali", "Integrazione europea"],
        ["In alto più a sinistra", "In alto più a sinistra", "In alto valori più liberali", "In alto maggiore favore all’integrazione"]):
    title(ax, head, sub)
    ax.set_ylim(-1.12,2.62)
    ax.set_yticks([-1,0,1,2])
    ax.set_xticks([1999,2004,2009,2014,2019,2024])
    for name,color in palette.items():
        for family, marker, style in (("camera","o","--"),("europee","s","-")):
            s = data[data.indicatore.eq(indicator) & data.territorio.eq(name) & data.famiglia.eq(family)].sort_values("anno")
            ax.plot(s.anno, s.scarto_standardizzato, lw=1.45, ls=style, color=color, alpha=.68)
            exact = s.fonte.eq("Ricostruzione già verificata")
            for measured, fill in ((exact,color),(~exact,PAPER)):
                ax.scatter(s.loc[measured,"anno"],s.loc[measured,"scarto_standardizzato"],
                           edgecolor=color, facecolor=fill, linewidth=1.2, marker=marker, s=26, zorder=4)
fig.text(.087,.049,"I punteggi degli esperti sono ponderati per i voti alle liste. Le linee collegano soltanto tornate della stessa famiglia.",
         color=SOFT,fontsize=9.4)
fig.savefig(HERE / "02-ches-quattro-assi-1999-2024.png", dpi=180)
