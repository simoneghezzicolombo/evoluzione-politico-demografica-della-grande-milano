"""Draw an aggregate-only figure from the published 1994 tables."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, MultipleLocator
import pandas as pd


HERE = Path(__file__).resolve().parent
PAPER = "#f6f3eb"
INK = "#192c2c"
MUTED = "#526562"
GRID = "#d8d9cf"
MARCH = "#31598b"
JUNE = "#a1344b"


def signed(value, _position=None):
    return f"{value:+.2f}".replace(".", ",").replace("-", "−") if abs(value) > 1e-8 else "0"


def panel(ax, title, subtitle):
    ax.annotate(title, (0, 1), xycoords="axes fraction", xytext=(0, 38), textcoords="offset points",
                ha="left", va="top", color=INK, fontsize=20, fontfamily="DejaVu Serif", fontweight="bold")
    ax.annotate(subtitle, (0, 1), xycoords="axes fraction", xytext=(0, 12), textcoords="offset points",
                ha="left", va="top", color=MUTED, fontsize=11)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(length=0, pad=8)
    ax.grid(axis="x", color=GRID, linewidth=.75, zorder=0)
    ax.set_axisbelow(True)


def main():
    plt.rcParams.update({"font.family": "DejaVu Sans", "figure.facecolor": PAPER, "axes.facecolor": PAPER,
                         "text.color": INK, "xtick.color": MUTED, "ytick.color": INK, "font.size": 12})
    points = pd.read_csv(HERE / "posizioni-ees-aggregate.csv")
    stats = pd.read_csv(HERE / "confronti-territoriali.csv")
    parties = pd.read_csv(HERE / "contributi-partiti.csv")
    fig = plt.figure(figsize=(16, 11))
    grid = fig.add_gridspec(2, 2, height_ratios=(1.03, .86), left=.21, right=.95, top=.76, bottom=.12, hspace=.64, wspace=.52)
    ax = fig.add_subplot(grid[0, :])
    left = fig.add_subplot(grid[1, 0])
    right = fig.add_subplot(grid[1, 1])
    fig.text(.07, .94, "MARZO E GIUGNO 1994", color=JUNE, fontsize=13, fontweight="bold")
    fig.text(.07, .878, "Il divario si vede in entrambe le urne", fontsize=38, fontfamily="DejaVu Serif", fontweight="bold")
    fig.text(.07, .836, "Le posizioni dei partiti rilevate dall’EES, ponderate con i voti di lista di 1.241 comuni della Grande Milano.",
             color=MUTED, fontsize=15)

    order = ["Vimercate", "Vimercatese", "Milano", "Olgiate Molgora", "Meratese", "Merate", "Monza",
             "Brianza centrale allargata", "Seregno", "Busto Arsizio"]
    scarto = stats.query('asse == "sinistra" and variante == "Italia ponderata" and riferimento == "Dieci province"')
    scarto = scarto.pivot(index="territorio", columns="elezione", values="scarto").reindex(order)
    panel(ax, "Dove si colloca il voto", "Scarto dalla media delle dieci province · punti sulla scala EES 1–10")
    ax.axvline(0, linewidth=1.5, color="#71817d", zorder=1)
    y = range(len(order))
    for i, (march, june) in enumerate(zip(scarto.camera_1994, scarto.europee_1994, strict=True)):
        if order[i] in {"Vimercate", "Meratese", "Brianza centrale allargata"}:
            ax.axhspan(i - .41, i + .41, facecolor="#eae9df", linewidth=0, zorder=.1)
        ax.plot([march, june], [i - .12, i + .12], color="#8a928d", linewidth=2, zorder=2)
    ax.scatter(scarto.camera_1994, [i - .12 for i in y], s=62, color=MARCH, edgecolor=PAPER, linewidth=.7, zorder=3)
    ax.scatter(scarto.europee_1994, [i + .12 for i in y], s=62, color=JUNE, edgecolor=PAPER, linewidth=.7, zorder=3)
    ax.set_yticks(y, order)
    ax.invert_yaxis()
    ax.set_xlim(-.46, .46)
    ax.xaxis.set_major_locator(MultipleLocator(.1))
    ax.xaxis.set_major_formatter(FuncFormatter(signed))
    ax.text(.002, -.155, "Più a destra", transform=ax.transAxes, color=MARCH, fontweight="bold", fontsize=11)
    ax.text(.997, -.155, "Più a sinistra", transform=ax.transAxes, ha="right", color=JUNE, fontweight="bold", fontsize=11)
    handles = [Line2D([], [], marker="o", markersize=8, linestyle="None", color=color, label=label)
               for color, label in [(MARCH, "Camera · marzo"), (JUNE, "Europee · giugno")]]
    ax.legend(handles=handles, loc="upper right", bbox_to_anchor=(1, 1.135), frameon=False, ncol=2, fontsize=12)

    panel(left, "Come erano percepiti i partiti", "Medie nazionali EES · da 1 sinistra a 10 destra")
    lr = points.query('asse == "sinistra" and variante == "Italia ponderata"').set_index("partito")["posizione_originale"].sort_values()
    ly = range(len(lr))
    left.axvline(5.5, linewidth=1.2, color="#88938d", zorder=1)
    for i, value in enumerate(lr):
        color = MARCH if value > 5.5 else JUNE
        left.hlines(i, min(value, 5.5), max(value, 5.5), color=color, alpha=.40, zorder=2)
        left.scatter(value, i, color=color, s=48, zorder=3)
        left.text(value + .23, i, f"{value:.2f}".replace(".", ","), ha="left", va="center", fontsize=10)
    left.set(yticks=list(ly), yticklabels=lr.index, xlim=(1, 10), xticks=[1, 3, 5.5, 8, 10],
             xticklabels=["1", "3", "5,5", "8", "10"])
    left.invert_yaxis()

    panel(right, "Da dove viene il divario", "Meratese meno Brianza centrale · contributi in punti EES")
    detail = parties.query('territorio == "Meratese" and riferimento == "Brianza centrale allargata"')
    detail = detail.pivot(index="partito", columns="elezione", values="contributo_scarto").sort_values("europee_1994", ascending=False)
    ry = range(len(detail))
    right.axvline(0, linewidth=1.2, color="#88938d", zorder=1)
    right.barh([i - .16 for i in ry], detail.camera_1994, height=.28, color=MARCH, zorder=2)
    right.barh([i + .16 for i in ry], detail.europee_1994, height=.28, color=JUNE, zorder=2)
    right.set(yticks=list(ry), yticklabels=detail.index, xlim=(-.033, .101), xticks=[-.02, 0, .02, .04, .06, .08, .10])
    right.xaxis.set_major_formatter(FuncFormatter(signed))
    right.invert_yaxis()

    fig.text(.07, .065, "Fonte: EES 1994, GESIS ZA2865, Eurobarometro 41.1 · campione italiano ponderato · voto proporzionale alla Camera.",
             color=MUTED, fontsize=10)
    fig.text(.07, .041, "Sette liste coperte, pari all’85,3% dei voti validi delle dieci province alla Camera e al 90,1% alle Europee.",
             color=MUTED, fontsize=10)
    fig.savefig(HERE / "il-doppio-voto-del-1994.png", dpi=168)


if __name__ == "__main__":
    main()
