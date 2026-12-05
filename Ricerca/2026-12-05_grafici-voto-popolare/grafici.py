"""Draw a party genealogy and a weighted alluvial of recalled votes."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, PathPatch, Rectangle
from matplotlib.path import Path as Bezier
import pandas as pd


HERE = Path(__file__).resolve().parent
PAPER = "#f7f4ed"
INK = "#202f2e"
MUTED = "#526562"
GOLD = "#b67a15"
RED = "#a83451"
BLUE = "#31598b"
INDIGO = "#685380"
GREEN = "#397969"
GRAY = "#737e79"
GROUPS = {"PDS": RED, "Rifondazione": "#852640", "Verdi": "#50885a", "PPI": GOLD,
          "Patto": "#ae786e", "Forza Italia": BLUE, "Lega Nord": GREEN, "AN": INDIGO, "Altre scelte": GRAY}


def percent(value):
    return f"{value:.1f}%".replace(".", ",")


def style():
    plt.rcParams.update({"font.family": "DejaVu Sans", "figure.facecolor": PAPER, "axes.facecolor": PAPER,
                         "text.color": INK, "xtick.color": MUTED, "ytick.color": MUTED})


def band(ax, x0, x1, lo0, hi0, lo1, hi1, color, alpha=.9, z=2):
    distance = (x1 - x0) * .46
    points = [(x0, lo0), (x0 + distance, lo0), (x1 - distance, lo1), (x1, lo1),
              (x1, hi1), (x1 - distance, hi1), (x0 + distance, hi0), (x0, hi0), (x0, lo0)]
    codes = [Bezier.MOVETO, Bezier.CURVE4, Bezier.CURVE4, Bezier.CURVE4, Bezier.LINETO,
             Bezier.CURVE4, Bezier.CURVE4, Bezier.CURVE4, Bezier.CLOSEPOLY]
    ax.add_patch(PathPatch(Bezier(points, codes), facecolor=color, alpha=alpha, edgecolor="none", zorder=z))


def genealogy():
    df = pd.read_csv(HERE / "quote-storiche.csv")
    fig = plt.figure(figsize=(16, 10.1))
    fig.text(.064, .946, "PARTITI E VOTO DI LISTA  ·  1992–2024", color=GOLD, fontsize=12, fontweight="bold")
    fig.text(.064, .882, "Dalla DC al PD, passando per la Margherita", fontsize=39, fontfamily="DejaVu Serif", fontweight="bold")
    fig.text(.064, .83, "I collegamenti seguono scissioni, alleanze e fusioni. Le barre mostrano il voto effettivo alle liste.", color=MUTED, fontsize=15)
    network = fig.add_axes([.075, .465, .85, .315]); network.set(xlim=(0, 15.1), ylim=(0, 4.1)); network.axis("off")
    nodes = {
        "dc": (1.0, 3.03, "DC", "1992", GOLD), "ppi": (3.45, 3.03, "PPI", "1994", GOLD),
        "prodi": (5.9, 3.03, "Popolari per Prodi", "1996 · lista comune", GOLD),
        "margh": (8.35, 3.03, "Margherita", "2001 · lista elettorale", GOLD),
        "ulivo": (10.8, 3.03, "L’Ulivo", "2006 · Camera", RED),
        "pd": (13.25, 3.03, "PD", "2007 · nascita", RED),
        "ds": (8.35, 1.87, "DS", "Sinistra postcomunista", RED),
        "ccd": (3.45, .73, "CCD", "1994", BLUE), "cdu": (5.9, 1.34, "CDU", "1995", BLUE),
        "centre": (8.35, .73, "CCD–CDU", "2001 · lista comune", BLUE), "udc": (10.8, .73, "UDC", "Dal 2002", BLUE),
    }
    for source, target, color in [("dc", "ppi", GOLD), ("ppi", "prodi", GOLD), ("prodi", "margh", GOLD),
                                  ("margh", "ulivo", GOLD), ("ulivo", "pd", RED), ("ds", "ulivo", RED),
                                  ("dc", "ccd", BLUE), ("ppi", "cdu", BLUE), ("ccd", "centre", BLUE),
                                  ("cdu", "centre", BLUE), ("centre", "udc", BLUE)]:
        x0, y0, *_ = nodes[source]
        x1, y1, *_ = nodes[target]
        band(network, x0 + .96, x1 - .96, y0 - .075, y0 + .075, y1 - .075, y1 + .075, color, alpha=.65)
    for x, y, name, subtitle, color in nodes.values():
        network.add_patch(FancyBboxPatch((x - .96, y - .37), 1.92, .74, boxstyle="round,pad=.02,rounding_size=.09",
                                         facecolor=PAPER, edgecolor=color, linewidth=1.35, zorder=3))
        network.text(x, y + .086, name, ha="center", va="center", fontweight="bold", fontsize=10.6, zorder=4)
        network.text(x, y - .16, subtitle, ha="center", va="center", fontsize=8.2, color=MUTED, zorder=4)
    network.text(14.98, 1.05, "I nastri indicano legami\nfra partiti. Hanno tutti\nlo stesso spessore.",
                 ha="right", va="center", fontsize=10, color=MUTED)

    fig.text(.103, .432, "Quanto pesano le liste nelle diverse tappe", fontfamily="DejaVu Serif", fontsize=23, fontweight="bold")
    charts = fig.add_axes([.105, .135, .808, .248]); charts.set_axisbelow(True); charts.grid(axis="y", color="#dadbd2", linewidth=.8)
    selected = df[(df.anno.ne(2006)) | (df.lista.eq("DL.LA MARGHERITA"))]
    table = selected.pivot(index="anno", columns="area", values="quota")
    positions = list(range(len(table)))
    labels = ["1992\nDC", "1994\nPPI", "1996\nPopolari per Prodi", "2001\nMargherita", "2006 · Senato\nMargherita",
              "2008\nPD", "2024 · Europee\nPD"]
    for i, (name, color) in enumerate([("Meratese", GOLD), ("Brianza centrale", GRAY)]):
        bars = charts.bar([x + (i - .5) * .33 for x in positions], table[name], width=.30, color=color, label=name)
        charts.bar_label(bars, labels=[percent(y) for y in table[name]], padding=3, fontsize=9.1, color=INK)
    charts.set(xticks=positions, xticklabels=labels, ylim=(0, 40), yticks=[0, 10, 20, 30, 40], yticklabels=["0%", "10%", "20%", "30%", "40%"])
    charts.tick_params(length=0, pad=8, labelsize=10)
    charts.legend(loc="upper right", frameon=False, ncol=2)
    for side in charts.spines.values():
        side.set_visible(False)
    fig.text(.064, .055, "Fonti: Ministero dell’Interno, Eligendo · voti validi di lista · Camera, salvo dove indicato.", color=MUTED, fontsize=10)
    fig.text(.064, .031, "La Margherita del 2001 e il PD riuniscono più componenti. Le quote si riferiscono all’intera lista.", color=MUTED, fontsize=10)
    fig.savefig(HERE / "01-dc-ppi-margherita-pd.png", dpi=162)


def observed():
    df = pd.read_csv(HERE / "flussi-ees-1994.csv")
    weights = df.pivot(index="camera", columns="europee", values="quota_del_campione_pct").reindex(index=GROUPS, columns=GROUPS) / 100
    rows = weights.sum(axis=1)
    cols = weights.sum(axis=0)
    graph = plt.figure(figsize=(15, 9.6))
    graph.text(.063, .944, "FLUSSI DICHIARATI · ITALIA 1994", color=GOLD, fontsize=12, fontweight="bold")
    graph.text(.063, .877, "Due voti a tre mesi di distanza", fontsize=39, fontfamily="DejaVu Serif", fontweight="bold")
    graph.text(.063, .825, "Le risposte di 1.009 persone che indicano una scelta in entrambe le consultazioni.", color=MUTED, fontsize=15)
    ax = graph.add_axes([.065, .222, .87, .53]); ax.axis("off"); ax.set(xlim=(0, 1), ylim=(0, 1))
    space = .018
    scale = 1 - space * (len(GROUPS) - 1)
    start = {}
    end = {}
    for totals, coords in [(rows, start), (cols, end)]:
        offset = 1.0
        for party, fraction in totals.items():
            height = fraction * scale
            coords[party] = (offset - height, offset)
            offset -= height + space
    start_cursor = {label: top for label, (_, top) in start.items()}
    end_cursor = {label: top for label, (_, top) in end.items()}
    for source in GROUPS:
        for target in GROUPS:
            h = weights.loc[source, target] * scale
            if h <= 0:
                continue
            top0, top1 = start_cursor[source], end_cursor[target]
            strong = source == "PPI"
            band(ax, .243, .757, top0 - h, top0, top1 - h, top1, GROUPS[source], alpha=.8 if strong else .32,
                 z=4 if strong else 2)
            start_cursor[source] -= h
            end_cursor[target] -= h
    for side, coords, totals in [("left", start, rows), ("right", end, cols)]:
        left = side == "left"
        for party, (bottom, top) in coords.items():
            y = (bottom + top) / 2
            ax.add_patch(Rectangle((.230 if left else .757, bottom), .013, top - bottom, facecolor=GROUPS[party], zorder=6))
            label = f"{party}   {percent(totals[party] * 100)}" if left else f"{percent(totals[party] * 100)}   {party}"
            ax.text(.221 if left else .779, y, label, ha="right" if left else "left", va="center", fontsize=12,
                    color=GOLD if party == "PPI" else INK, fontweight="bold" if party == "PPI" else "normal")
    graph.text(.085, .775, "Camera · marzo", fontsize=16, fontfamily="DejaVu Serif", fontweight="bold")
    graph.text(.915, .775, "Europee · giugno", fontsize=16, fontfamily="DejaVu Serif", fontweight="bold", ha="right")
    ppi = df[df.camera.eq("PPI")].set_index("europee")
    graph.text(.064, .151, "Chi aveva indicato il PPI a marzo", color=GOLD, fontsize=14, fontweight="bold")
    graph.text(.064, .107, f"{percent(ppi.loc['PPI', 'quota_del_partito_di_marzo_pct'])} conferma il PPI   ·   "
               f"{percent(ppi.loc['Forza Italia', 'quota_del_partito_di_marzo_pct'])} indica Forza Italia   ·   "
               f"{percent(ppi.loc['Patto', 'quota_del_partito_di_marzo_pct'])} indica il Patto", fontsize=14)
    graph.text(.064, .044, "Fonte: European Election Study 1994, GESIS ZA2865 · campione italiano ponderato · voto ricordato nel sondaggio.",
               color=MUTED, fontsize=10)
    graph.text(.064, .021, "Lo spessore dei nastri è proporzionale alla quota ponderata sul campione. Patto raggruppa Patto per l’Italia e Patto Segni.",
               color=MUTED, fontsize=10)
    graph.savefig(HERE / "02-flussi-dichiarati-1994.png", dpi=162)


if __name__ == "__main__":
    style()
    genealogy()
    observed()
