"""Draw the 1996 three-way race and the relative advantage on the two ballots."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import pandas as pd


HERE = Path(__file__).resolve().parent
PAPER = "#f6f3eb"
INK = "#192c2c"
MUTED = "#566661"
GRID = "#d8d9cf"
RED = "#a1344b"
BLUE = "#31598b"
GREEN = "#327463"
GOLD = "#a77428"
GRAY = "#818a83"


def signed(value, _=None):
    return (f"{value:+.1f}" if value else "0").replace(".", ",").replace("-", "−")


def panel(ax, title, caption, axis="y"):
    ax.annotate(title, (0, 1), xycoords="axes fraction", xytext=(0, 40), textcoords="offset points",
                ha="left", va="top", color=INK, fontsize=21, fontfamily="DejaVu Serif", fontweight="bold")
    ax.annotate(caption, (0, 1), xycoords="axes fraction", xytext=(0, 13), textcoords="offset points",
                ha="left", va="top", color=MUTED, fontsize=11)
    ax.set_axisbelow(True)
    ax.grid(axis=axis, color=GRID, linewidth=.75)
    ax.tick_params(length=0, pad=8)
    for spine in ax.spines.values():
        spine.set_visible(False)


def main():
    series = pd.read_csv(HERE / "due-schede-territori.csv").query('territorio == "Meratese"').set_index("anno")
    gaps = pd.read_csv(HERE / "scarti-territoriali.csv").query(
        'territorio == "Meratese" and riferimento == "Brianza centrale allargata"').set_index("anno")
    district = pd.read_csv(HERE / "confronti-stesso-collegio.csv").query("anno == 2001").set_index("territorio")
    plt.rcParams.update({"font.family": "DejaVu Sans", "figure.facecolor": PAPER, "axes.facecolor": PAPER,
                         "text.color": INK, "xtick.color": MUTED, "ytick.color": INK, "font.size": 12})
    fig = plt.figure(figsize=(14.5, 10.1))
    grid = fig.add_gridspec(2, 2, left=.16, right=.95, top=.76, bottom=.125, hspace=.72, wspace=.20, height_ratios=(1, .63))
    left = fig.add_subplot(grid[0, 0])
    right = fig.add_subplot(grid[0, 1])
    lower = fig.add_subplot(grid[1, :])
    fig.text(.063, .945, "CAMERA DEI DEPUTATI  ·  1994–2001", color=RED, fontsize=12, fontweight="bold")
    fig.text(.063, .88, "Il Meratese nel voto di collegio", fontsize=39, fontfamily="DejaVu Serif", fontweight="bold")
    fig.text(.063, .828, "Due schede della stessa elezione mostrano un vantaggio relativo più ampio di quello delle sole liste.",
             fontsize=15, color=MUTED)

    panel(left, "La gara a tre del 1996", "Meratese · quote sulle schede valide del collegio")
    for column, color, label in [("u_sx_pct", RED, "Progressisti / Ulivo"), ("u_dx_pct", BLUE, "Centrodestra")]:
        left.plot(series.index, series[column], color=color, marker="o", linewidth=2.4, label=label)
    left.scatter(1996, series.loc[1996, "u_lega_ind_pct"], s=68, color=GREEN, edgecolor=PAPER, linewidth=1, zorder=5,
                 marker="D", label="Lega autonoma")
    left.annotate("36,1%", (1996, 36.13), textcoords="offset points", xytext=(0, 12), ha="center", color=RED, fontsize=10)
    left.annotate("32,2% Lega", (1996, 32.19), textcoords="offset points", xytext=(-10, -14), ha="right", color=GREEN, fontsize=10)
    left.annotate("31,7% Polo", (1996, 31.68), textcoords="offset points", xytext=(10, -14), color=BLUE, fontsize=10)
    left.annotate("43,4%", (2001, 43.42), textcoords="offset points", xytext=(8, -3), va="center", color=RED, fontsize=10)
    left.annotate("51,2%", (2001, 51.20), textcoords="offset points", xytext=(8, 1), va="center", color=BLUE, fontsize=10)
    left.set(xlim=(1993.65, 2002.1), ylim=(13, 69), xticks=[1994, 1996, 2001], yticks=[20, 30, 40, 50, 60])
    left.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.0f}%"))
    left.legend(loc="upper right", frameon=False, fontsize=10, handlelength=1.6)

    panel(right, "Il divario con la Brianza centrale", "Meratese meno Brianza centrale · punti percentuali")
    for column, color, marker, label in [("p_saldo_pp", GOLD, "o", "Voto di lista"), ("u_saldo_pp", RED, "s", "Voto di collegio")]:
        right.plot(gaps.index, gaps[column], color=color, marker=marker, linewidth=2.4, label=label)
        for year, value in gaps[column].items():
            right.annotate(signed(value), (year, value), textcoords="offset points", xytext=(0, 9 if marker == "s" else -17),
                           ha="center", color=color, fontsize=10)
    right.set(xlim=(1993.65, 2002.1), ylim=(0, 18.5), xticks=[1994, 1996, 2001], yticks=[0, 4, 8, 12, 16])
    right.legend(loc="lower right", frameon=False, fontsize=10, handlelength=1.6)

    panel(lower, "Nel 2001, Olgiate spicca anche a parità di collegio",
          "Differenza fra scheda di collegio e scheda di lista, rispetto agli altri comuni dello stesso collegio · punti percentuali", axis="x")
    order = ["Olgiate Molgora", "Vimercate", "Meratese", "Merate", "Montevecchia"]
    values = district.differenza_tra_schede.loc[order]
    lower.axvline(0, color="#85908a", linewidth=1.5)
    lower.barh(order, values, height=.54, color=[RED if x > .2 else GRAY if abs(x) < .2 else BLUE for x in values], zorder=2)
    for name, value in values.items():
        lower.text(value + (.2 if value >= 0 else -.2), name, signed(value), ha="left" if value >= 0 else "right",
                   va="center", fontsize=10)
    lower.set(xlim=(-6.5, 9), xticks=[-6, -4, -2, 0, 2, 4, 6, 8])
    lower.xaxis.set_major_formatter(FuncFormatter(lambda value, _: (f"{value:+.0f}" if value else "0").replace("-", "−")))
    lower.invert_yaxis()

    fig.text(.063, .06, "Fonte: Ministero dell’Interno, Eligendo · 1.223 comuni in tutte le tornate · Brianza centrale allargata (31 comuni).",
             color=MUTED, fontsize=10)
    fig.text(.063, .034, "Nel 1994 il centrodestra somma Polo delle Libertà e AN. Nel 1996 il Polo corre separato dalla Lega. Nel 2001 la CdL comprende la Lega.",
             color=MUTED, fontsize=10)
    fig.savefig(HERE / "lista-e-collegio.png", dpi=168)


if __name__ == "__main__":
    main()
