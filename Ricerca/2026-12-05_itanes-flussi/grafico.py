"""Render the published aggregate flow matrix as an alluvial diagram."""
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import pandas as pd


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "2026-12-05_grafici-voto-popolare"))
from grafici import band, percent, style, INK, MUTED, GOLD  # noqa: E402


def positions(values, gap, scale):
    sizes = values * scale
    margin = (1 - scale - gap * (len(values) - 1)) / 2
    top = 1 - margin - (sizes.shift(fill_value=0) + gap).cumsum() + gap
    return top, sizes


def main():
    style()
    data = pd.read_csv(HERE / "matrice-itanes.csv")
    weights = data.pivot(index="origin", columns="dest", values="quota_totale") / 100
    y = {
        "PPI": GOLD, "Forza Italia": "#31598b", "Lega": "#397969", "AN": "#685380",
        "PDS e RC": "#a83451", "Altre liste": "#b0806d", "Coalizione o risposta generica": "#758489",
        "Astensione": "#657457", "Bianca o nulla": "#aaaa9b", "Non dichiarato": "#969a94",
    }
    weights = weights.reindex(index=data.origin.unique(), columns=y.keys())
    gap = .017
    total_in, total_out = weights.sum(axis=1), weights.sum(axis=0)
    scale = 1 - gap * (max(len(total_in), len(total_out)) - 1)
    bands = weights * scale
    top_in, size_in = positions(total_in, gap, scale)
    top_out, size_out = positions(total_out, gap, scale)
    next_in, next_out = top_in.copy(), top_out.copy()

    fig = plt.figure(figsize=(15, 9.6))
    fig.text(.063, .945, "ITANES 1994  ·  2.600 INTERVISTATI", color=GOLD, fontsize=12, fontweight="bold")
    fig.text(.063, .877, "Dopo l’ultimo voto alla DC", fontsize=38, fontfamily="DejaVu Serif", fontweight="bold")
    fig.text(.063, .824, "Voto alla Camera dichiarato nel 1994 per entrambe le elezioni. In evidenza chi indicò la DC nel 1992.",
             color=MUTED, fontsize=13.8)
    ax = fig.add_axes([.065, .222, .87, .53])
    ax.axis("off")
    ax.set(xlim=(0, 1), ylim=(0, 1))
    for source in weights.index:
        for target in weights.columns:
            height = bands.loc[source, target]
            if height <= 0:
                continue
            a, b = next_in[source], next_out[target]
            selected = source == "DC"
            band(ax, .223, .698, a - height, a, b - height, b, y[target],
                 alpha=.81 if selected else .23, z=4 if selected else 2)
            next_in[source] -= height
            next_out[target] -= height
    for left, totals, tops, sizes in [(True, total_in, top_in, size_in), (False, total_out, top_out, size_out)]:
        for label in totals.index:
            col = (GOLD if label == "DC" else "#7f8a84") if left else y[label]
            ax.add_patch(Rectangle((.21 if left else .698, tops[label] - sizes[label]), .013, sizes[label],
                                   facecolor=col, edgecolor="none", zorder=6))
            tx = f"{label}   {percent(100 * totals[label])}" if left else f"{percent(100 * totals[label])}   {label}"
            vertical = tops[label] - sizes[label] / 2
            vertical += .008 if not left and label == "Astensione" else 0
            vertical -= .006 if not left and label == "Bianca o nulla" else 0
            ax.text(.198 if left else .723, vertical, tx, ha="right" if left else "left", va="center",
                    fontsize=10.4, color=col if label == "DC" else INK,
                    fontweight="bold" if label == "DC" else "normal")
    fig.text(.067, .777, "1992 · Camera", fontsize=15, fontfamily="DejaVu Serif", fontweight="bold")
    fig.text(.69, .777, "1994 · Camera, proporzionale", fontsize=15, fontfamily="DejaVu Serif", fontweight="bold")
    dc = data[data.origin.eq("DC")].set_index("dest").quota_origine
    fig.text(.063, .153, "Tra i 424 intervistati che indicano la DC nel 1992", fontsize=14, color=GOLD, fontweight="bold")
    fig.text(.063, .11, f"{percent(dc['Forza Italia'])} Forza Italia   ·   {percent(dc['PPI'])} PPI   ·   "
             f"{percent(dc['Non dichiarato'] + dc['Coalizione o risposta generica'])} senza lista identificabile",
             fontsize=15)
    fig.text(.063, .043, "Fonte: ITANES 1994, domande 14, 27 e 34. Quote ponderate sul campione. "
             "La voce «Non dichiarato» include chi non ricorda o non risponde.", fontsize=9.6, color=MUTED)
    fig.savefig(HERE / "flussi-itanes-1992-1994.png", dpi=170)


if __name__ == "__main__":
    main()
