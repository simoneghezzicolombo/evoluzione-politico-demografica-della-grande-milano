"""Draw contrasts on the three ballots with an identical set of peer towns."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter
import pandas as pd


HERE = Path(__file__).resolve().parent
PAPER = "#f6f3eb"
INK = "#192c2c"
MUTED = "#526562"
GRID = "#d8d9cf"
PALETTE = {"saldo_p": "#ad761e", "saldo_u": "#a1344b", "saldo_s": "#267469"}
MARKER = {"saldo_p": "o", "saldo_u": "s", "saldo_s": "D"}
NAMES = {"saldo_p": "Camera · liste", "saldo_u": "Camera · candidati", "saldo_s": "Senato · candidati"}


def signed(value, _=None):
    return (f"{value:+.1f}" if abs(value) >= .05 else "0").replace(".", ",").replace("-", "−")


def panel(ax, title, caption):
    ax.annotate(title, (0, 1), xycoords="axes fraction", xytext=(0, 40), textcoords="offset points",
                ha="left", va="top", color=INK, fontsize=22, fontfamily="DejaVu Serif", fontweight="bold")
    ax.annotate(caption, (0, 1), xycoords="axes fraction", xytext=(0, 13), textcoords="offset points",
                ha="left", va="top", color=MUTED, fontsize=11)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=GRID, linewidth=.75)
    ax.axhline(0, color="#83908a", linewidth=1)
    ax.tick_params(length=0, pad=8)
    for spine in ax.spines.values():
        spine.set_visible(False)


def plot(ax, data, adjust):
    for column, color in PALETTE.items():
        line = data[column].sort_index()
        ax.plot(line.index, line, color=color, marker=MARKER[column], markersize=6.1,
                linewidth=2.15, linestyle="--" if column == "saldo_p" else "-", zorder=3)
        pos = adjust[column]
        ax.annotate(signed(line.loc[2001]), (2001, line.loc[2001]), textcoords="offset points", xytext=pos,
                    ha="left", va="center", color=color, fontsize=12, fontweight="bold")
    ax.set(xlim=(1993.55, 2002.6), xticks=[1994, 1996, 2001])


def main():
    local = pd.read_csv(HERE / "stessi-candidati-camera-e-senato.csv")
    area = pd.read_csv(HERE / "scarti-territoriali.csv")
    plt.rcParams.update({"font.family": "DejaVu Sans", "figure.facecolor": PAPER, "axes.facecolor": PAPER,
                         "text.color": INK, "xtick.color": MUTED, "ytick.color": INK, "font.size": 12})
    fig = plt.figure(figsize=(14.5, 9.8))
    grid = fig.add_gridspec(2, 2, left=.115, right=.95, top=.73, bottom=.155, height_ratios=(1.05, .73), hspace=.65, wspace=.23)
    olgiate = fig.add_subplot(grid[0, 0])
    vimercate = fig.add_subplot(grid[0, 1])
    lower = fig.add_subplot(grid[1, :])
    fig.text(.063, .941, "ELEZIONI POLITICHE  ·  1994–2001", color=PALETTE["saldo_s"], fontsize=13, fontweight="bold")
    fig.text(.063, .876, "A Olgiate il vantaggio si ripete al Senato", fontsize=35, fontfamily="DejaVu Serif", fontweight="bold")
    fig.text(.063, .826, "Scarto sinistra–destra in punti percentuali · valori positivi indicano un voto relativamente più a sinistra.",
             color=MUTED, fontsize=14)
    panel(olgiate, "Olgiate Molgora", "Rispetto agli altri 23 comuni con gli stessi candidati")
    panel(vimercate, "Vimercate", "Rispetto agli altri 10 comuni con gli stessi candidati")
    plot(olgiate, local.query('territorio == "Olgiate Molgora"').set_index("anno"),
         {"saldo_p": (9, -5), "saldo_u": (9, 8), "saldo_s": (9, -6)})
    plot(vimercate, local.query('territorio == "Vimercate"').set_index("anno"),
         {"saldo_p": (10, -5), "saldo_u": (10, 9), "saldo_s": (10, -4)})
    for ax in (olgiate, vimercate):
        ax.set(ylim=(-2, 27), yticks=[0, 5, 10, 15, 20, 25])
    panel(lower, "Il divario tra Meratese e Brianza centrale", "Saldo del Meratese meno saldo della Brianza centrale allargata")
    plot(lower, area.query('territorio == "Meratese" and riferimento == "Brianza centrale allargata"').set_index("anno"),
         {"saldo_p": (9, -5), "saldo_u": (9, 7), "saldo_s": (9, 0)})
    lower.set(ylim=(0, 18), yticks=[0, 4, 8, 12, 16])
    lower.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.0f}"))
    handles = [Line2D([], [], color=PALETTE[col], marker=MARKER[col], markersize=6, linewidth=2.15,
                      linestyle="--" if col == "saldo_p" else "-", label=NAMES[col]) for col in PALETTE]
    fig.legend(handles=handles, loc="lower left", bbox_to_anchor=(.108, .074), frameon=False, ncol=3, fontsize=11.5)
    fig.text(.063, .048, "Fonte: Ministero dell’Interno, Eligendo · 1.207 comuni nel pannello comune, di cui 24 meratesi e 30 della Brianza centrale.",
             color=MUTED, fontsize=10)
    fig.text(.063, .024, "Il confronto nei riquadri in alto tiene fisse entrambe le candidature di collegio. Al Senato allora votavano gli iscritti dai 25 anni.",
             color=MUTED, fontsize=10)
    fig.savefig(HERE / "tre-schede-camera-senato.png", dpi=168)


if __name__ == "__main__":
    main()
