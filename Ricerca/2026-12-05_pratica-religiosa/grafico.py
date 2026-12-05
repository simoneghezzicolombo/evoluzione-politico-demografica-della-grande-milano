"""Draw the change in the relationship between church attendance and recalled voting."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MultipleLocator
import pandas as pd


HERE = Path(__file__).resolve().parent
PAPER = "#f6f3eb"
INK = "#192c2c"
MUTED = "#526562"
GRID = "#d8d9cf"
CAMERA = "#396481"
EUROPE = "#a1344b"
COLORS = {"DC": "#ad6f0b", "PPI": "#ad6f0b", "Forza Italia": "#31598b", "PCI": "#a1344b",
          "PDS e RC": "#a1344b", "Lega Nord": "#2a7466", "AN": "#6e547b"}
PRACTICE = ["Rara o mai", "Saltuaria", "Settimanale"]


def decorate(ax, title, subtitle):
    ax.annotate(title, (0, 1), xycoords="axes fraction", xytext=(0, 44), textcoords="offset points",
                ha="left", va="top", color=INK, fontsize=22, fontfamily="DejaVu Serif", fontweight="bold")
    ax.annotate(subtitle, (0, 1), xycoords="axes fraction", xytext=(0, 15), textcoords="offset points",
                ha="left", va="top", color=MUTED, fontsize=11)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(length=0, pad=8)


def party_profiles(ax, values, names):
    for party in names:
        y = values[party]
        ax.plot(range(3), y, label=party, color=COLORS[party], linewidth=2.4, marker="o", markersize=6.2)
    ax.set(xlim=(-.26, 2.64), ylim=(-1.5, 67), xticks=[0, 1, 2], xticklabels=PRACTICE)
    ax.yaxis.set_major_locator(MultipleLocator(15))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.0f}%"))
    ax.grid(axis="y", color=GRID, linewidth=.75)
    ax.legend(loc="upper left", frameon=False, ncol=2, fontsize=11, borderaxespad=.15, handlelength=1.5)


def main():
    plt.rcParams.update({"font.family": "DejaVu Sans", "figure.facecolor": PAPER, "axes.facecolor": PAPER,
                         "text.color": INK, "xtick.color": MUTED, "ytick.color": INK, "font.size": 12})
    shares = pd.read_csv(HERE / "quote-per-pratica.csv")
    profiles = shares.query('campione == "Italia" and onda == "Prima onda post-europee" and pesi == "peso"')
    trends = profiles.pivot(index=["elezione", "pratica"], columns="partito", values="quota_pct")
    fits = pd.read_csv(HERE / "associazioni-aggiustate-1994.csv")
    estimates = fits.query('campione == "Italia" and specifica == "Sociodemografico e orientamento a 10 valori" and pratica == "Settimanale" and riferimento == "Saltuaria"').set_index(["elezione", "partito"])

    fig = plt.figure(figsize=(14, 10.4))
    grid = fig.add_gridspec(2, 2, left=.115, right=.95, top=.75, bottom=.125, hspace=.66, wspace=.23, height_ratios=(1.03, .72))
    old = fig.add_subplot(grid[0, 0])
    new = fig.add_subplot(grid[0, 1])
    contrast = fig.add_subplot(grid[1, :])
    fig.text(.06, .943, "EUROPEAN ELECTION STUDIES  ·  ITALIA", color=EUROPE, fontsize=12, fontweight="bold")
    fig.text(.06, .88, "Dopo la DC, il voto dei praticanti si divide", color=INK, fontsize=34, fontfamily="DejaVu Serif", fontweight="bold")
    fig.text(.06, .831, "Voto dichiarato dagli intervistati cattolici, secondo la frequenza ai riti religiosi.", fontsize=15, color=MUTED)
    decorate(old, "Europee 1989", "Prima rilevazione dopo il voto · 607 risposte valide")
    decorate(new, "Europee 1994", "Prima rilevazione dopo il voto · 530 risposte valide")
    party_profiles(old, trends.loc["Europee 1989"].reindex(PRACTICE), ["DC", "PCI"])
    party_profiles(new, trends.loc["Europee 1994"].reindex(PRACTICE), ["Forza Italia", "PPI", "PDS e RC", "Lega Nord", "AN"])

    decorate(contrast, "La pratica settimanale distingue ancora il PPI", "Differenza rispetto ai praticanti saltuari, tenendo conto di profilo sociale, territorio e autocollocazione · punti percentuali")
    parties = ["PPI", "Lega Nord", "Forza Italia", "PDS e RC", "AN"]
    y = range(len(parties))
    contrast.axvline(0, color="#71817d", linewidth=1.4)
    for election, offset, color in [("Camera 1994", -.15, CAMERA), ("Europee 1994", .15, EUROPE)]:
        items = estimates.loc[election].loc[parties]
        contrast.errorbar(items.stima_pp, [p + offset for p in y],
                          xerr=[items.stima_pp - items.ci_basso_pp, items.ci_alto_pp - items.stima_pp],
                          fmt="o", color=color, capsize=3, linewidth=1.7, markersize=6, label=election)
    contrast.set(yticks=list(y), yticklabels=parties, xlim=(-21, 21), ylim=(4.6, -.65))
    contrast.legend(loc="lower right", frameon=False, fontsize=11, ncol=2)
    contrast.xaxis.set_major_locator(MultipleLocator(5))
    contrast.xaxis.set_major_formatter(FuncFormatter(lambda value, _: (f"{value:+.0f}" if value else "0").replace("-", "−")))
    contrast.grid(axis="x", color=GRID, linewidth=.75)

    fig.text(.06, .054, "Fonti: EES 1989 (GESIS ZA2320) e EES 1994 (ZA2865). I pannelli in alto mostrano alcune delle liste dichiarate.", color=MUTED, fontsize=10)
    fig.text(.06, .031, "Sotto, entrambe le onde dopo le Europee 1994. Intervalli indicativi al 95% da errori robusti, senza correzione per il disegno campionario.", color=MUTED, fontsize=10)
    fig.savefig(HERE / "pratica-religiosa-e-voto.png", dpi=165)


if __name__ == "__main__":
    main()
