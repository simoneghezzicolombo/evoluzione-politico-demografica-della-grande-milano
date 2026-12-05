"""Draw the historical municipality's two ballots side by side."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter
import pandas as pd


HERE = Path(__file__).resolve().parent
INK = "#192c2c"
MUTED = "#566661"
GRID = "#dbdcd1"
PAPER = "#f6f3eb"
RED = "#a1344b"
BLUE = "#31598b"
GRAY = "#818a83"


def fmt(value, signed=False):
    return (f"{value:+.1f}" if signed else f"{value:.1f}").replace(".", ",").replace("-", "−")


def panel(ax, title, caption):
    ax.annotate(title, (0, 1), xycoords="axes fraction", xytext=(0, 45), textcoords="offset points",
                ha="left", va="top", color=INK, fontsize=22, fontfamily="DejaVu Serif", fontweight="bold")
    ax.annotate(caption, (0, 1), xycoords="axes fraction", xytext=(0, 15), textcoords="offset points",
                ha="left", va="top", color=MUTED, fontsize=11)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=GRID, linewidth=.75)
    ax.tick_params(length=0, pad=8)
    for spine in ax.spines.values():
        spine.set_visible(False)


def main():
    electorate = pd.read_csv(HERE / "risultati-stesso-giorno.csv").set_index("COMUNE")
    named = ["OLGIATE MOLGORA", "MONTEVECCHIA", "CERNUSCO LOMBARDONE", "VIGANO'", "BRIVIO", "PEREGO",
             "SANTA MARIA HOE'", "BARZANO'", "SIRTORI", "VIMERCATE", "PIOLTELLO", "TRECATE", "NIBIONNO", "OLGIATE COMASCO"]
    pretty = ["Olgiate Molgora", "Montevecchia", "Cernusco Lombardone", "Viganò", "Brivio", "Perego",
              "Santa Maria Hoè", "Barzanò", "Sirtori", "Vimercate", "Pioltello", "Trecate", "Nibionno", "Olgiate Comasco"]
    choices = electorate.loc[named]
    y = [i if i < 9 else i + .68 for i in range(len(choices))]
    plt.rcParams.update({"font.family": "DejaVu Sans", "figure.facecolor": PAPER, "axes.facecolor": PAPER,
                         "text.color": INK, "xtick.color": MUTED, "ytick.color": INK, "font.size": 12})
    fig, (left, right) = plt.subplots(1, 2, figsize=(14.5, 9.5), sharey=True,
                                     gridspec_kw={"width_ratios": [1, 1.36], "wspace": .15})
    fig.subplots_adjust(left=.228, right=.938, top=.7, bottom=.16)
    fig.text(.064, .942, "13 MAGGIO 2001  ·  GRANDE MILANO", color=RED, fontsize=13, fontweight="bold")
    fig.text(.064, .877, "Due schede, due esiti", fontsize=39, fontfamily="DejaVu Serif", fontweight="bold")
    fig.text(.064, .823, "Olgiate Molgora e Montevecchia eleggono il centrosinistra, mentre alla Camera prevale la Casa delle Libertà.",
             fontsize=14, color=MUTED)
    panel(left, "Camera", "Ulivo meno Casa delle Libertà · punti percentuali")
    panel(right, "Sindaco", "Quota del candidato più votato · primo turno")
    for ax in (left, right):
        for line in y[:2]:
            ax.axhspan(line - .415, line + .415, facecolor="#ebe6d9", linewidth=0, zorder=.1)
        ax.axhline(8.82, color="#a6aaa0", linewidth=.8)
    parliament = choices.camera_saldo_pp
    left.barh(y, parliament, height=.54, color=[RED if x > 0 else BLUE for x in parliament], zorder=2)
    left.axvline(0, color="#85908a", linewidth=1.5)
    for yy, margin in zip(y, parliament, strict=True):
        left.text(margin + (.85 if margin >= 0 else -.85), yy, fmt(margin, True), ha="left" if margin >= 0 else "right",
                  va="center", fontsize=10)
    left.set(yticks=y, yticklabels=pretty, xlim=(-45, 14), xticks=[-40, -30, -20, -10, 0, 10], ylim=(y[-1] + .6, -.65))
    left.xaxis.set_major_formatter(FuncFormatter(lambda value, _: (f"{value:+.0f}" if value else "0").replace("-", "−")))
    fraction = choices.comunali_quota_primo_pct
    colors = choices.comunali_classe_primo.map(lambda s: RED if s.startswith("centrosinistra") else BLUE if s.startswith("centrodestra") else GRAY)
    right.barh(y, fraction, height=.54, color=colors, zorder=2)
    right.axvline(50, color="#85908a", linewidth=1.2, linestyle=(0, (3, 3)))
    for yy, share in zip(y, fraction, strict=True):
        right.text(share + 1.4, yy, fmt(share) + "%", va="center", fontsize=10)
    right.set(xlim=(0, 83), xticks=[0, 20, 40, 50, 60, 80])
    right.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.0f}%"))
    fig.legend(handles=[Patch(facecolor=RED, label="Ulivo / centrosinistra"), Patch(facecolor=BLUE, label="Casa delle Libertà / centrodestra"),
                        Patch(facecolor=GRAY, label="Orientamento locale indeterminato")],
               loc="lower left", bbox_to_anchor=(.216, .083), frameon=False, ncol=3, fontsize=10.4)
    fig.text(.064, .048, "Fonte: Ministero dell’Interno, Eligendo · Camera uninominale e comunali dello stesso giorno · 185 comuni storici raccordati.",
             color=MUTED, fontsize=10)
    fig.text(.064, .025, "Sopra la linea, nove comuni storici del Meratese. Sotto, cinque casi di confronto. L’archivio documenta le liste collegate al candidato.",
             color=MUTED, fontsize=10)
    fig.savefig(HERE / "due-schede-stesso-giorno.png", dpi=168)


if __name__ == "__main__":
    main()
